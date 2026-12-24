// EDUCATIONAL ONLY — NOT COMPILED AGAINST UNITY IN THIS RELEASE.
// PurrNet NetworkAnimator is the documented API for synchronized triggers.
// Call TriggerPunch ONLY from the authoritative controller under your Network Rules.
using PurrNet;
using UnityEngine;

public class ExampleNetworkAnimator : MonoBehaviour
{
    [SerializeField] private NetworkAnimator networkAnimator;

    public void TriggerPunch()
    {
        if (networkAnimator == null)
        {
            Debug.LogError("Assign a NetworkAnimator with its target Animator configured (Inspector or SetAnimator).");
            return;
        }
        networkAnimator.SetTrigger("Punch");
    }
}
