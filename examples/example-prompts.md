# Example Prompts

| You want | Say |
| :------- | :-- |
| Know what is broken | `Scan this repo for retired models and breaking parameters.` |
| Upgrade Claude | `Migrate this repo to claude-opus-5-5.` |
| Cut cost | `Move the classification calls in src/ to claude-haiku-5-5. Keep the output format.` |
| Upgrade OpenAI | `Migrate our gpt-5.5 calls to gpt-6.2-sol.` |
| Upgrade Gemini | `Upgrade our Gemini calls to gemini-helium.` |
| Switch provider | `Port services/assistant from OpenAI to Claude Sonnet 5.5. Keep the JSON contract and tools.` |
| Fix a broken swap | `We changed the model ID and now get 400s. Find the cause and fix it.` |
| Fix quiet agents | `Our agent shows nothing between tool calls since the upgrade. Fix it.` |
| Finish someone's work | `Another agent started migrating services/chat. Check what is done and finish it.` |
| Staged rollout | `Put the new model behind a flag and give me a canary plan.` |
| Measure it | `Upgrade and benchmark old against new on tests/evals/.` |
