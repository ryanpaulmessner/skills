// Reader's words for FactoryStageLog.tla, for the /statechart skill's view option.
const where: Record<string, string> = {
  none: "No build yet",
  prepared: "Worktree prepared",
  "startup-failed": "Start attempted, startup not confirmed",
  "startup-failed after design": "Start attempted after a design round, startup not confirmed",
  design: "Design round, or waiting for the design pick",
  "picked-live": "Live build at design with the owner's pick recorded",
  building: "Builder building",
  reviewing: "Coordinator reviewing",
  fixing: "Builder in a fix round",
  "try-it": "Coordinator running a trial before publish",
  publishing: "Publish passed its gates, pull request not posted",
  awaiting: "Pull request waiting for Approve",
  approved: "Approve verified, merge command printed",
  merged: "Merge verified, retiring",
  ended: "Build retired",
};

export const title = "A build through dispatch, and what its stage log says";

export const state = (v: any) => `${where[v.pos]} | log: ${v.stage}`;

const steps: Record<string, string> = {
  Prepare: "launch.py prepare",
  PrepareResearchRevision: "launch.py prepare after the owner sends back cleaned-up research",
  SelfStart: "the --self coordinator starts",
  Launch: "launch.py start",
  StartupFailed: "launch.py start cannot confirm startup",
  StartupFallback: "launch.py fallback continues the build after a startup limit",
  Restart: "launch.py restart",
  ReviewStart: "launch.py review-start",
  Round: "launch.py round (with or without --sent-back)",
  AfterPickRound: "launch.py round sends the picked design to the live build",
  EnterTryIt: "the coordinator logs try-it after review",
  PublishGates: "closeout.py publish passes its gates",
  PublishPost: "closeout.py publish posts the pull request",
  Approved: "closeout.py approved <ticket>",
  RetireTicket: "closeout.py retire verifies the merge",
  RetireBranch: "closeout.py retire removes the branch",
  RetireUnchanged: "closeout.py retire of a build with no commits",
  RetireDesign: "closeout.py retire --design-round",
  RunPrintedCommand: "the coordinator runs the printed loop_record.py stage command",
  Work: "the builder commits",
  OwnerApproves: "Ryan presses Approve",
  Merge: "gh pr merge succeeds",
  Finished: "nothing more happens",
};

export const step = (action: string, from: any, to: any) => {
  const label = steps[action] ?? action;
  return to.faults > from.faults ? `${label} [one log write fails]` : label;
};
