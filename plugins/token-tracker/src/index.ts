import { Plugin } from '@opencode-ai/plugin';

export class TokenTrackerPlugin extends Plugin {
  async activate() {
    console.log("TokenTrackerPlugin activated");
    // Plugin logic to intercept LLM usage will go here
  }
}
