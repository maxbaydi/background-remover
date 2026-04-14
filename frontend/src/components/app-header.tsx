export function AppHeader() {
  return (
    <header className="border-b border-border bg-card/80 backdrop-blur-sm">
      <div className="container mx-auto flex max-w-4xl items-center gap-2 px-4 py-4">
        <img
          src="/app-logo.png"
          alt=""
          aria-hidden="true"
          className="size-8 shrink-0 object-contain"
        />
        <h1 className="text-xl font-semibold tracking-tight text-foreground">
          Background Remover
        </h1>
      </div>
    </header>
  )
}
