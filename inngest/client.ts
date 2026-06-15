import { Inngest } from "inngest";
import type { GenerateRequestedData } from "../lib/types";

/** Typed Inngest client. Events the app can send. */
type Events = {
  "content/generate.requested": { data: GenerateRequestedData };
};

export const inngest = new Inngest({
  id: "ai-persona-studio",
  schemas: {
    "content/generate.requested": { data: {} as GenerateRequestedData },
  } as never,
});

export type { Events };
