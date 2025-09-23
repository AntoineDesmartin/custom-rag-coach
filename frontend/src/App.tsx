import Chat from "./components/Chat";

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-zinc-50 to-zinc-100">
      <div className="mx-auto max-w-3xl px-4 py-8">
        <header className="sticky top-0 z-10 -mx-4 mb-4 border-b bg-white/70 backdrop-blur supports-[backdrop-filter]:bg-white/60">
          <div className="mx-auto max-w-3xl px-4 py-4 flex items-center justify-between">
            <h1 className="text-2xl font-semibold tracking-tight">
              <span className="bg-gradient-to-r from-green-600 to-green-600 bg-clip-text text-transparent">
                Nutrition Coach
              </span>
              <span> 🥦</span>
            </h1>
            <span className="text-xs text-zinc-500"></span>
          </div>
        </header>

        <Chat />
      </div>
    </div>
  );
}
