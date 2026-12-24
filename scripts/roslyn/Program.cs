// Optional Roslyn SYNTAX audit, not an Unity semantic compilation.
// Supply a Unity project root as the sole arg. Does not execute project code.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

if (args.Length != 1 || !Directory.Exists(args[0]))
{
    Console.Error.WriteLine("usage: dotnet run --project scripts/roslyn/PurrNetReplayAudit.csproj -- <Unity-project-root>");
    return 2;
}
string root = Path.GetFullPath(args[0]);
var files = Directory.EnumerateFiles(root, "*.cs", SearchOption.AllDirectories)
    .Where(p => !p.Substring(root.Length).Split(Path.DirectorySeparatorChar)
        .Any(x => x is "Library" or "PackageCache" or ".git" or "Temp"))
    .Where(p => new FileInfo(p).Length < 2_000_000)
    .OrderBy(p => p).ToList();

var types = new Dictionary<string,List<TypeDeclarationSyntax>>(StringComparer.Ordinal);
foreach (string file in files)
{
    var tree = CSharpSyntaxTree.ParseText(File.ReadAllText(file), path:file);
    foreach (var t in tree.GetRoot().DescendantNodes().OfType<TypeDeclarationSyntax>())
    {
        // Include parent namespace to avoid collisions for common type names.
        string ns = string.Join(".",t.Ancestors().OfType<BaseNamespaceDeclarationSyntax>().Reverse().Select(x=>x.Name.ToString()));
        string id = ns + ":" + t.Identifier.ValueText;
        if (!types.TryGetValue(id, out var group)) types[id]=group=new();
        group.Add(t);
    }
}

int findings=0;
string[] predictedBases = {
    "PredictedIdentity", "DeterministicIdentity", "PredictedModule", "PredictedStateNode",
    "PredictedStateMachine", "PredictedTransform", "PredictedRigidbody", "PredictedRigidbody2D",
    "PredictedProjectile3D", "PredictedPhysicsCallbacks"
};
foreach (var group in types)
{
    bool predicted=group.Value.Any(c => c.BaseList?.Types.Any(t =>
        predictedBases.Any(b => t.Type.ToString().Contains(b,StringComparison.Ordinal))) == true);
    if (!predicted) continue;
    var methods=group.Value.SelectMany(c=>c.Members.OfType<MethodDeclarationSyntax>())
        .GroupBy(m=>m.Identifier.ValueText).ToDictionary(g=>g.Key,g=>g.ToList());
    var rpcMethods=group.Value.SelectMany(c=>c.Members.OfType<MethodDeclarationSyntax>())
        .Where(m=>m.AttributeLists.SelectMany(a=>a.Attributes).Any(a=>
            a.Name.ToString().Contains("ServerRpc",StringComparison.Ordinal) ||
            a.Name.ToString().Contains("ObserversRpc",StringComparison.Ordinal) ||
            a.Name.ToString().Contains("TargetRpc",StringComparison.Ordinal)))
        .Select(m=>m.Identifier.ValueText).ToHashSet();
    var audioFields=group.Value.SelectMany(c=>c.Members.OfType<FieldDeclarationSyntax>())
        .Where(f=> new[]{"AudioSource","ParticleSystem","VisualEffect"}.Any(t=>f.Declaration.Type.ToString().Contains(t)))
        .SelectMany(f=>f.Declaration.Variables.Select(v=>v.Identifier.ValueText)).ToHashSet();
    foreach (var rootMethod in methods.Where(kv=>kv.Key is "Simulate" or "LateSimulate" or "StateSimulate" or "SimulationStart").SelectMany(kv=>kv.Value))
    {
        var visited=new HashSet<MethodDeclarationSyntax>();
        var reported=new HashSet<string>();
        void Report(SyntaxNode node, string trace, string reason, string expr)
        {
            var loc=node.GetLocation().GetLineSpan();
            string key=$"{loc.Path}:{loc.StartLinePosition.Line+1}:{reason}:{expr}";
            if (!reported.Add(key)) return;
            Console.WriteLine($"REVIEW {loc.Path}:{loc.StartLinePosition.Line+1} via {trace}: {reason} [{expr}]");
            findings++;
        }
        void Explore(MethodDeclarationSyntax m, string trace)
        {
            if (!visited.Add(m) || trace.Split(" -> ").Length > 15)return;
            foreach (var ident in m.DescendantNodes().OfType<IdentifierNameSyntax>())
            {
                if (ident.Identifier.ValueText == "isCatchingUpFrames")
                    Report(ident,trace,"catching-up frame branch in replay",ident.ToString());
            }
            foreach (var access in m.DescendantNodes().OfType<MemberAccessExpressionSyntax>())
            {
                string receiver=access.Expression.ToString();
                string member=access.Name.Identifier.ValueText;
                if (receiver is "Time" or "UnityEngine.Time" && member is
                    "deltaTime" or "fixedDeltaTime" or "time" or "frameCount" or "realtimeSinceStartup" or
                    "unscaledDeltaTime" or "unscaledTime" or "fixedTime" or "fixedUnscaledTime" or
                    "timeAsDouble" or "unscaledTimeAsDouble" or "fixedTimeAsDouble" or
                    "realtimeSinceStartupAsDouble" or "smoothDeltaTime" or "timeSinceLevelLoad")
                    Report(access,trace,"Unity/frame time in replay",access.ToString());
                else if (receiver is "DateTime" or "System.DateTime" or "DateTimeOffset" or "System.DateTimeOffset" && member is "Now" or "UtcNow")
                    Report(access,trace,"wall-clock time in replay",access.ToString());
                else if (receiver is "Environment" or "System.Environment" && member is "TickCount" or "TickCount64")
                    Report(access,trace,"non-deterministic tick count in replay",access.ToString());
                else if (receiver is "Random" or "UnityEngine.Random" && member is
                    "value" or "insideUnitSphere" or "insideUnitCircle" or "onUnitSphere" or
                    "rotation" or "rotationUniform")
                    Report(access,trace,"non-predicted RNG in replay",access.ToString());
                else if (receiver is "Keyboard" or "Mouse" or "Gamepad" or "Touchscreen" or
                    "UnityEngine.InputSystem.Keyboard" or "UnityEngine.InputSystem.Mouse" or
                    "UnityEngine.InputSystem.Gamepad" or "UnityEngine.InputSystem.Touchscreen" && member is "current")
                    Report(access,trace,"live input device in replay",access.ToString());
                else if (receiver is "Input" or "UnityEngine.Input" && (member.StartsWith("mouse",StringComparison.Ordinal) || member.StartsWith("touch",StringComparison.Ordinal)))
                    Report(access,trace,"live input property in replay",access.ToString());
            }
            foreach (var creation in m.DescendantNodes().OfType<ObjectCreationExpressionSyntax>())
            {
                string typeName=creation.Type.ToString();
                if (typeName is "Random" or "System.Random")
                    Report(creation,trace,"non-predicted System.Random in replay",creation.ToString());
                else if (typeName is "HttpClient" or "System.Net.Http.HttpClient")
                    Report(creation,trace,"external HTTP client in replay",creation.ToString());
            }
            foreach (var call in m.DescendantNodes().OfType<InvocationExpressionSyntax>())
            {
                string expr=call.Expression.ToString();
                string member=call.Expression switch
                {
                    IdentifierNameSyntax id=>id.Identifier.ValueText,
                    MemberAccessExpressionSyntax ma=>ma.Name.Identifier.ValueText,
                    _=>""
                };
                string receiver=call.Expression is MemberAccessExpressionSyntax access?access.Expression.ToString():"";
                string? reason=null;
                if (receiver is "Input" or "UnityEngine.Input" or "Time" or "UnityEngine.Time" or "UnityEngine.Random" or "Random" or
                    "PlayerPrefs" or "Analytics" or "UnityWebRequest" or "Stopwatch" or "File" or "System.IO.File" or
                    "Directory" or "System.IO.Directory" or "HttpClient" ||
                    receiver.StartsWith("Input.") || receiver.StartsWith("Time."))reason="live input/time/network/persistence in replay";
                if (receiver is "Guid" or "System.Guid" && member == "NewGuid")reason="non-deterministic Guid.NewGuid in replay";
                if (receiver is "Debug" or "UnityEngine.Debug" && member.StartsWith("Log",StringComparison.Ordinal))reason="Debug.Log side effect in replay";
                if (member is "Instantiate" or "Destroy" or "DestroyImmediate")reason="ordinary Unity spawn/despawn in replay";
                if (rpcMethods.Contains(member))reason="RPC method invoked inside replay";
                if ((member is "Play" or "PlayOneShot" or "Emit") &&
                    (audioFields.Contains(receiver)||receiver is "AudioSource" or "ParticleSystem"))reason="audio/particles in replay";
                else if (member is "Play" or "PlayOneShot" or "Emit")reason="possible visual-only side effect (inspect receiver type)";
                if (member is "Send" or "SendAsync" && (receiver.Contains("UnityWebRequest") || receiver.Contains("HttpClient")))reason="network request in replay";
                if (reason is not null)
                    Report(call,trace,reason,expr);
                if (call.Expression is IdentifierNameSyntax idName && methods.TryGetValue(idName.Identifier.ValueText,out var callee))
                    foreach (var target in callee) Explore(target,trace+" -> "+idName.Identifier.ValueText);
            }
        }
        Explore(rootMethod,rootMethod.Identifier.ValueText);
    }
    string[] classicSyncTypes = { "SyncVar", "SyncList", "SyncDictionary", "SyncHashSet", "SyncTimer", "SyncLazyRef" };
    foreach (var field in group.Value.SelectMany(c=>c.Members.OfType<FieldDeclarationSyntax>()))
    {
        string typeText=field.Declaration.Type.ToString();
        string? match=classicSyncTypes.FirstOrDefault(s =>
            typeText == s || typeText.StartsWith(s + "<", StringComparison.Ordinal) || typeText.Contains("." + s, StringComparison.Ordinal));
        if (match is not null)
        {
            var loc=field.GetLocation().GetLineSpan();
            Console.WriteLine($"REVIEW {loc.Path}:{loc.StartLinePosition.Line+1}: Classic {match} alongside predicted source: inspect whether outside predicted simulation [{typeText}]");
            findings++;
        }
    }
}
Console.WriteLine($"Roslyn syntax issues: {findings}. Advisory only; no semantic model resolving Unity symbols, async delegates, dispatch, or generated code.");
return findings>0?1:0;
