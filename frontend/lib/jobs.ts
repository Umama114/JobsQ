// A job's steps, in the order the user follows them. Applying isn't a step: the user applies on the company's site,
// ideally after asking for a referral (some companies don't count a referral made after the application).
export const STEPS = [
  { key: "resume", label: "Tailor your resume" },
  { key: "research", label: "Find people who can refer you" },
  { key: "linkedin", label: "LinkedIn messages" },
  { key: "email", label: "Referral emails" },
  { key: "prep", label: "Interview prep" },
] as const;

export const STATUS_TONE: Record<string, string> = { saved: "amber", applied: "blue", interviewing: "violet", offer: "green", rejected: "red", archived: "" };
export const STATUS_LABEL: Record<string, string> = { saved: "To apply", applied: "Applied", interviewing: "Interviewing", offer: "Offer", rejected: "Rejected", archived: "Archived" };
export const STATUSES = ["saved", "applied", "interviewing", "offer", "rejected", "archived"];

type AgentAction = { kind: "agent"; agent: string; label: string };
export type Next = {
  title: string;
  text: string;
  // what the main button does: run an agent, tell us the company shortlisted the user, or nothing
  action: AgentAction | { kind: "shortlisted"; label: string } | null;
  also?: AgentAction;
  apply?: boolean;        // show "Open the job", the resume PDF, and "I've applied" until the user has applied
  shortlisted?: boolean;  // show "I've been shortlisted" as a second button
};

export const SHORTLISTED_LABEL = "I've been shortlisted";
export const APPLIED_LABEL = "I've applied";

// Shown beside the apply buttons: applying through a job site and being referred can clash at some companies.
export const REFERRAL_NOTE = "Good to know: some companies count only one route per candidate. If you apply through a job site and are also referred, " +
  "the referral may not be counted. Where you can, let your contact refer you first, or ask them how their company handles it.";

// The one thing to do next on a job. Shown as the big button in its thread and on its card.
export function nextStep(status: string, done: Record<string, boolean>): Next {
  if (!done.resume) return { title: "Tailor your resume for this job", text: "A one-page resume that matches this job, from your real experience only.", action: { kind: "agent", agent: "resume", label: "Tailor my resume" } };
  const waiting = !done.prep && (status === "saved" || status === "applied");
  const side = { apply: true, shortlisted: true };
  if (waiting && !done.research) return { title: "Get referred, and apply", text: "Ask someone at the company to refer you, then apply with your tailored PDF.", action: { kind: "agent", agent: "research", label: "Find referrals" }, ...side };
  if (waiting && !done.linkedin) return { title: "Message them on LinkedIn", text: "Short, personal notes for each person. You send them yourself.", action: { kind: "agent", agent: "linkedin", label: "Write LinkedIn messages" }, also: !done.email ? { kind: "agent", agent: "email", label: "Write emails" } : undefined, ...side };
  if (waiting && !done.email) return { title: "Email them", text: "Referral emails you can open in Gmail, ready to send.", action: { kind: "agent", agent: "email", label: "Write referral emails" }, ...side };
  if (waiting) return { title: "Apply, then wait to hear back", text: "Apply if you haven't yet. When the company shortlists you, tell us and we'll prepare you for the interview.", action: { kind: "shortlisted", label: SHORTLISTED_LABEL }, apply: true };
  if (!done.prep) return { title: "Prepare for the interview", text: "Real interview questions for this company, and a plan.", action: { kind: "agent", agent: "prep", label: "Prepare me" } };
  return { title: "You're ready. Good luck!", text: "Ask anything below, or update the status when you hear back.", action: null };
}

export const nextLabel = (status: string, done: Record<string, boolean>) => {
  const n = nextStep(status, done);
  return n.action ? n.title : "All steps done";
};
