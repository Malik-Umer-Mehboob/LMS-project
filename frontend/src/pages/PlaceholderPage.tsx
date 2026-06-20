export default function PlaceholderPage({ title, phase }: { title: string; phase: string }) {
  return (
    <div className="text-center py-20">
      <h1 className="text-3xl font-bold mb-4">{title}</h1>
      <p className="text-base-content/60">This section will be built in {phase}.</p>
    </div>
  )
}
