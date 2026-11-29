import { Link } from "react-router-dom";

const pillars = [
  {
    number: "01",
    title: "Projects & tasks",
    description:
      "Plan work, assign ownership, and keep delivery visible across your team.",
  },
  {
    number: "02",
    title: "Team collaboration",
    description:
      "Bring people, project context, and conversations into one workspace.",
  },
  {
    number: "03",
    title: "Developer activity",
    description:
      "Connect GitHub to understand repository and delivery activity in context.",
  },
];

export default function App() {
  return (
    <main className="min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(14,165,233,0.12),transparent_42%)]" />
      <div className="relative mx-auto flex min-h-screen max-w-7xl flex-col px-6">
        <header className="flex items-center justify-between border-b border-white/10 py-6">
          <Link
            to="/"
            className="flex items-center gap-3 rounded focus-visible:outline focus-visible:outline-2 focus-visible:outline-sky-400"
            aria-label="DevSphere home"
          >
            <span className="grid size-9 place-items-center rounded-xl bg-sky-400 font-bold text-slate-950">
              D
            </span>
            <span className="text-lg font-semibold tracking-tight">
              DevSphere
            </span>
          </Link>
          <span className="rounded-full border border-sky-300/20 bg-sky-300/5 px-3 py-1 text-xs font-medium text-sky-200">
            Developer workspace
          </span>
        </header>

        <section className="grid flex-1 items-center gap-14 py-20 lg:grid-cols-[1.1fr_0.9fr]">
          <div>
            <p className="mb-5 text-sm font-semibold uppercase tracking-[0.2em] text-sky-300">
              Your work, in context
            </p>
            <h1 className="max-w-3xl text-5xl font-semibold leading-[1.08] tracking-tight sm:text-6xl">
              A clearer view of your{" "}
              <span className="text-sky-300">developer workflow.</span>
            </h1>
            <p className="mt-7 max-w-xl text-lg leading-8 text-slate-400">
              DevSphere is bringing projects, team collaboration, and GitHub
              activity together in one thoughtful workspace.
            </p>
            <p className="mt-8 inline-flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-slate-300">
              <span className="size-2 rounded-full bg-emerald-400" />
              Workspace foundation is ready; product modules are being built
              incrementally.
            </p>
          </div>

          <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-6 shadow-2xl shadow-sky-950/30 sm:p-8">
            <p className="text-sm font-medium text-slate-400">
              One connected workspace
            </p>
            <div className="mt-6 space-y-3">
              {pillars.map((pillar) => (
                <article
                  className="flex gap-4 rounded-xl border border-white/[0.07] bg-white/[0.025] p-4"
                  key={pillar.number}
                >
                  <span className="pt-0.5 font-mono text-sm text-sky-300">
                    {pillar.number}
                  </span>
                  <div>
                    <h2 className="font-medium text-slate-100">
                      {pillar.title}
                    </h2>
                    <p className="mt-1 text-sm leading-6 text-slate-400">
                      {pillar.description}
                    </p>
                  </div>
                </article>
              ))}
            </div>
            <p className="mt-6 border-t border-white/10 pt-5 text-xs leading-5 text-slate-500">
              API health checks are available at{" "}
              <code className="text-slate-300">/api/v1/health/ready</code>.
              Authentication and workspace features will arrive in subsequent
              milestones.
            </p>
          </div>
        </section>

        <footer className="border-t border-white/10 py-5 text-xs text-slate-500">
          DevSphere · Built for focused, collaborative software delivery
        </footer>
      </div>
    </main>
  );
}
