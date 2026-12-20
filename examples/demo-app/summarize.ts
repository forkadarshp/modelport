import OpenAI from "openai";

const openai = new OpenAI();
export const thread = () => openai.beta.threads.create();
export const summarize = (input: string) =>
  openai.responses.create({ model: "gpt-5", input });
export const tag = (input: string) =>
  openai.responses.create({ model: "gpt-4o-mini", input });
