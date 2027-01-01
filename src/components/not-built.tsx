/** Scaffold placeholder. Remove once every screen is built. */
export function NotBuilt({ title, task }: { title: string; task: string }) {
  return (
    <section>
      <h1 className="font-semibold text-2xl">{title}</h1>
      <p>Not built yet. See {task} in ROADMAP.md.</p>
    </section>
  );
}
