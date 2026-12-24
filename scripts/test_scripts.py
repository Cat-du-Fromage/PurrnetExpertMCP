#!/usr/bin/env python3
"""Offline integration tests for skill tooling, including local Git clone and complete indexing."""
from __future__ import annotations
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import inspect_project
import docs_catalog
import doc_coverage_matrix
import check_doc_versions
import audit_dedicated_readiness
import find_api
import guard_predicted_code
import route_docs
import sync_sources


def write(root, path, data):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(data, encoding='utf-8')
    return dest


def git(*args, cwd=None):
    r = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True, check=True)
    return r.stdout.strip()


class SkillScriptsTests(unittest.TestCase):
    def test_inspect_purrnet_and_purrdiction_separately(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, 'ProjectSettings/ProjectVersion.txt', 'm_EditorVersion: 6000.3.11f1\n')
            write(root, 'Packages/manifest.json', json.dumps({'dependencies': {
                'dev.purrnet.purrnet': 'https://github.com/PurrNet/PurrNet.git?path=/Assets/PurrNet#release',
                'dev.purrnet.purrdiction': 'https://github.com/PurrNet/PurrDiction.git?path=/Assets/PurrDiction#release',
            }}))
            write(root, 'Packages/packages-lock.json', json.dumps({'dependencies': {
                'dev.purrnet.purrnet': {'version': '1.25.0', 'hash': 'abc123', 'source': 'git'},
                'dev.purrnet.purrdiction': {'version': '1.4.0', 'hash': 'def456', 'source': 'git'},
            }}))
            write(root, 'Assets/PurrNet/package.json', '{"name":"dev.purrnet.purrnet","version":"1.25.0"}')
            write(root, 'Assets/PurrDiction/package.json', '{"name":"dev.purrnet.purrdiction","version":"1.4.0"}')
            with patch.object(sys, 'argv', ['inspect_project.py', str(root)]):
                with contextlib.redirect_stdout(io.StringIO()) as f:
                    rc = inspect_project.main()
            data = json.loads(f.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data['purrdiction_detected'])
            self.assertEqual(len(data['packages']), 2)
            versions = {p['name']: p['lock_version'] for p in data['packages']}
            self.assertEqual(versions['dev.purrnet.purrdiction'], '1.4.0')
            self.assertEqual(versions['dev.purrnet.purrnet'], '1.25.0')
            write(root, 'Assets/PurrDiction/Runtime/Controller.cs', 'public void SanitizeInput() {}')
            self.assertIn(root / 'Assets/PurrDiction', list(find_api.roots(root)))

    def test_guard_detects_bad_predicted_tick(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write(Path(tmp), 'Assets/Player.cs', '''
            class Player : PredictedIdentity<Foo, Bar> {
              protected override void Simulate(Foo input, ref Bar state, float delta) {
                var tick = Time.deltaTime;
                float damage = UnityEngine.Random.value;
                var clone = Instantiate(prefab);
                Input.GetKeyDown(KeyCode.A);
              }
            }
            ''')
            issues = guard_predicted_code.inspect(path)
            reasons = {x[2] for x in issues}
            self.assertIn('Unity/frame time', reasons)
            self.assertIn('Non-predicted RNG', reasons)
            self.assertIn('Classic Unity spawning', reasons)
            self.assertIn('Live input in replay', reasons)

    def test_summary_broken_path_fails_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            all_required = docs_catalog.CRITICAL
            for path in all_required:
                write(root, path, '# test')
            write(root, 'SUMMARY.md', '[x](client-side-prediction/best-practices.md)\n')
            index = root.parent / 'unrelated-index.json'
            index.write_text(json.dumps({'files': [{'path': p} for p in all_required]}))
            with contextlib.redirect_stdout(io.StringIO()) as f:
                self.assertEqual(docs_catalog.coverage(root, index), 0, f.getvalue())
            write(root, 'SUMMARY.md', '[x](nonexistent.md)\n')
            with contextlib.redirect_stdout(io.StringIO()) as f:
                self.assertEqual(docs_catalog.coverage(root, index), 1)

    def test_offline_git_clone_sync_indexes_all_pages_not_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            upstream = root / 'PurrDocs-upstream'
            upstream.mkdir()
            git('init', '-b', 'main', str(upstream))
            git('config', 'commit.gpgsign', 'false', cwd=upstream)
            git('config', 'user.name', 'Skill Test', cwd=upstream)
            git('config', 'user.email', 'skill-test@example.com', cwd=upstream)
            for path in docs_catalog.CRITICAL:
                write(upstream, path, '# ' + path)
            write(upstream, 'tools/future-new-module/novel-api.md', '# newly added page\nExampleFoo')
            write(upstream, 'SUMMARY.md', '[New](tools/future-new-module/novel-api.md)\n' +
                  '[Best Practices](client-side-prediction/best-practices.md)\n')
            git('add', '.', cwd=upstream)
            git('commit', '-m', 'initial', cwd=upstream)
            target = root / 'cache' / 'official-docs'
            with patch.object(sync_sources, 'SOURCE_URL', str(upstream)), \
                 patch.object(sys, 'argv', ['sync_sources.py', '--output', str(target)]):
                with contextlib.redirect_stdout(io.StringIO()) as f:
                    rc = sync_sources.main()
            self.assertEqual(rc, 0, f.getvalue())
            index = target.parent / 'docs-index.json'
            data = json.loads(index.read_text())
            self.assertEqual(data['markdown_count'], len(docs_catalog.CRITICAL) + 1)
            self.assertTrue(any(x['path'] == 'tools/future-new-module/novel-api.md' for x in data['files']))
            with contextlib.redirect_stdout(io.StringIO()) as f:
                self.assertEqual(docs_catalog.coverage(target, index), 0, f.getvalue())
            # New file in PurrDocs without a refresh is not silently claimed as already synced.
            write(upstream, 'tools/future-new-module/second.md', '# Second')
            git('add', '.', cwd=upstream)
            git('commit', '-m', 'second', cwd=upstream)
            self.assertFalse((target / 'tools/future-new-module/second.md').exists())
            with patch.object(sync_sources, 'SOURCE_URL', str(upstream)), \
                 patch.object(sys, 'argv', ['sync_sources.py', '--output', str(target), '--refresh']):
                with contextlib.redirect_stdout(io.StringIO()) as f:
                    rc = sync_sources.main()
            self.assertEqual(rc, 0, f.getvalue())
            self.assertTrue((target / 'tools/future-new-module/second.md').exists())
            data = json.loads(index.read_text())
            self.assertEqual(data['markdown_count'], len(docs_catalog.CRITICAL) + 2)
            with contextlib.redirect_stdout(io.StringIO()) as f:
                self.assertEqual(docs_catalog.coverage(target, index), 0, f.getvalue())

    def test_check_doc_versions_ignores_stale_cache_and_fenced_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, 'Packages/manifest.json', json.dumps({'dependencies': {}}))
            write(root, 'Packages/packages-lock.json', json.dumps({'dependencies': {}}))
            write(root, 'Library/PackageCache/dev.purrnet.purrdiction@stale/package.json',
                  '{"name":"dev.purrnet.purrdiction","version":"1.4.0"}')
            ver, src = check_doc_versions.detect(root, 'prediction')
            self.assertIsNone(ver)
            self.assertIn('INACTIVE', src)
        md = '```md\n{% version range=">=9.9.9" %}\nfake\n{% endversion %}\n```\n{% version range=">=1.4.0" %}\nreal\n{% endversion %}\n'
        gates = check_doc_versions.gate_ranges(md)
        self.assertEqual(len(gates), 1)
        self.assertEqual(gates[0]['range'], '>=1.4.0')

    def test_guard_predicted_code_state_node_and_expression_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write(Path(tmp), 'Assets/RunState.cs', '''
            class RunState : PredictedStateNode<MoveState> {
              protected override void StateSimulate(ref MoveState state, float delta) => TriggerFx();
              void TriggerFx() { var dt = Time.deltaTime; }
            }
            ''')
            issues = guard_predicted_code.inspect(path)
            self.assertTrue(any('Unity/frame time' in x[2] and x[1] == 'StateSimulate' for x in issues), issues)

            expanded = write(Path(tmp), 'Assets/Proj.cs', '''
            class Proj : PredictedProjectile3D {
              public SyncList<int> badList;
              protected override void SimulationStart() {
                var t = Time.unscaledTimeAsDouble;
                var d = DateTimeOffset.UtcNow;
                var g = Guid.NewGuid();
                var r = Random.insideUnitCircle;
                if (isCatchingUpFrames) DestroyImmediate(gameObject);
              }
            }
            ''')
            exp_issues = guard_predicted_code.inspect(expanded)
            reasons = {x[2] for x in exp_issues}
            self.assertIn('Unity/frame time', reasons)
            self.assertIn('Non-predicted RNG', reasons)
            self.assertIn('Classic Unity spawning', reasons)
            self.assertIn('Catching-up frame branch in replay', reasons)
            self.assertTrue(any('SyncList' in r for r in reasons), reasons)

    def test_audit_dedicated_readiness_string_url_and_runlocally_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, 'Assets/Boot.cs', '''
            using PurrNet;
            public class Boot : NetworkBehaviour {
                void Check() { var url = "https://example.test/api"; if (isHost) StartServer(); }
                [ObserversRpc(runLocally: false)] void NotifyFalse() {}
                [ObserversRpc(runLocally: true)] void NotifyTrue() {}
            }
            ''')
            report = audit_dedicated_readiness.analyze_project(root)
            codes = [(f['code'], f['line']) for f in report['findings']]
            self.assertTrue(any(c == 'HOST_DEPENDENCY' for c, _ in codes), codes)
            rpc_lines = [ln for c, ln in codes if c == 'OBSERVER_RPC_SERVER_INIT']
            self.assertEqual(len(rpc_lines), 1, codes)

    def test_new_routes_and_cheetah_coverage_classification(self):
        expected_routes = {
            'HostMigrationOrchestrator graceful handoff': 'host-migration',
            'reconnexion joueur en cours de partie': 'reconnection-session-recovery',
            'SyncVar vs RPC vs Broadcast': 'sync-mechanism-decision',
            'Client-Only Builds PURRNET_CLIENT_ONLY_BUILDS': 'code-stripping',
            'NetworkLOD distance throttling': 'network-lod',
            'floating origin shift NetworkTransform': 'floating-origin',
            'PurrBackend PurrServices cloud code': 'purrbackend-services',
            'Publish web game WebGL hosting': 'web-games-hosting',
            'Migrating from Mirror to PurrNet': 'migration-conversion',
            'Convert from FishNet to PurrNet': 'migration-conversion',
            'PredictedRigidbody 3D setup': 'predicted-components',
            'PredictedTransform interpolation': 'predicted-components',
            'PredictedViewAttachment in PurrDiction scenes': 'predicted-components',
            'NetworkIdentity object pool HierarchyPool': 'network-pooling',
            'UniTask integration with PurrNet': 'ecosystem-integrations',
            'Troubleshooting common error not connecting': 'troubleshooting-general',
            'test with friends parrelsync': 'testing-playtests',
            'CreateBot isBot fake player': 'bots',
            'PurrLobby Nakama provider setup': 'lobby-workflow',
            'SyncArray and SyncQueue collections': 'sync-serialization',
        }
        for prompt, route_id in expected_routes.items():
            with self.subTest(prompt=prompt):
                ids = [r['id'] for r in route_docs.detailed_route(prompt)['routes']]
                self.assertIn(route_id, ids, ids)
        sync_docs = route_docs.detailed_route('SyncArray and SyncQueue')['docs']
        self.assertIn('systems-and-modules/network-modules/sync-types/synclist-1.md', sync_docs)
        self.assertIn('systems-and-modules/network-modules/sync-types/synclist-1-1.md', sync_docs)
        lobby_docs = route_docs.detailed_route('PurrLobby Nakama')['docs']
        self.assertIn('tools/purrlobby/nakama.md', lobby_docs)
        bot_docs = route_docs.detailed_route('CreateBot')['docs']
        self.assertIn('systems-and-modules/bots.md', bot_docs)
        self.assertEqual(route_docs.detailed_route('SyncVar vs RPC vs Broadcast')['guides'][0], 'core/sync-types-decision.md')
        self.assertEqual(route_docs.detailed_route('choisir comment synchroniser un message')['guides'][0], 'core/sync-types-decision.md')
        self.assertEqual(route_docs.detailed_route('quel mécanisme de synchronisation choisir')['guides'][0], 'core/sync-types-decision.md')
        self.assertEqual(route_docs.detailed_route('how to sync a message in PurrNet')['guides'][0], 'core/sync-types-decision.md')
        self.assertEqual(route_docs.detailed_route('HostMigrationOrchestrator')['guides'][0], 'core/host-migration.md')
        self.assertEqual(route_docs.detailed_route('reconnexion joueur en cours de partie')['guides'][0], 'core/reconnection-and-late-join.md')
        self.assertEqual(route_docs.detailed_route('PurrBackend cloud code')['guides'][0], 'addons/purrbackend-services-workflow.md')
        # "mirror predicted" must not trigger Mirror migration
        mirror_pred = [r['id'] for r in route_docs.detailed_route('mirror predicted prefab with NetworkIdentity')['routes']]
        self.assertNotIn('migration-conversion', mirror_pred)

        rules = json.loads((HERE.parent / 'references/task-routes.json').read_text(encoding='utf-8'))['rules']
        classified = doc_coverage_matrix.classify({
            'services/backend/new-page.md',
            'cheetah/godot/README.md',
            'systems-and-modules/host-migration/README.md',
        }, rules)
        self.assertIn('services/backend/new-page.md', classified['unrouted_technical'])
        self.assertEqual(classified['prelaunch'], ['cheetah/godot/README.md'])
        self.assertEqual(classified['critical_unrouted'], [])

    def test_find_api_and_inspect_project_live_ids_and_stale_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, 'ProjectSettings/ProjectVersion.txt', 'm_EditorVersion: 6000.3.11f1\n')
            write(root, 'Packages/manifest.json', json.dumps({'dependencies': {}}))
            write(root, 'Packages/packages-lock.json', json.dumps({'dependencies': {}}))
            write(root, 'Assets/PurrVoice/Runtime/Voice.cs', 'public class VoicePlayer {}')
            write(root, 'Assets/ThirdParty/Nested/PurrServices/package.json', '{"name":"dev.purrnet.services","version":"1.5.0"}')
            write(root, 'Library/PackageCache/dev.purrnet.purrdiction@stale/package.json', '{"name":"dev.purrnet.purrdiction","version":"1.4.0"}')
            found_roots = list(find_api.roots(root))
            self.assertIn(root / 'Assets/PurrVoice', found_roots)
            self.assertFalse(any('PackageCache' in str(r) for r in found_roots))
            with patch.object(sys, 'argv', ['inspect_project.py', str(root)]):
                with contextlib.redirect_stdout(io.StringIO()) as f:
                    rc = inspect_project.main()
            self.assertEqual(rc, 0)
            data = json.loads(f.getvalue())
            self.assertFalse(data['purrdiction_detected'])
            self.assertTrue(any(p['name'] == 'dev.purrnet.services' for p in data['packages']))

    def test_docs_catalog_excludes_cheetah_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, 'SUMMARY.md', '[A](cheetah/a.md)\n')
            write(root, 'cheetah/a.md', '# CheetahConsensusOnly\n')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(docs_catalog.search(root, 'CheetahConsensusOnly', '', 10), 1)
                self.assertEqual(docs_catalog.search(root, 'CheetahConsensusOnly', 'cheetah', 10), 0)
                self.assertEqual(docs_catalog.search(root, 'CheetahConsensusOnly', '', 10, include_cheetah=True), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
