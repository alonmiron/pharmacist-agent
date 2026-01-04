import Chat from './components/Chat'

function App() {
  return (
    <div className="min-h-screen h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-white flex flex-col items-center p-4">
      <div className="w-full max-w-5xl flex flex-col flex-1">
        <header className="text-center mb-4">
          <h1 className="text-3xl font-bold text-gray-900">Pharmacist AI Assistant</h1>
          <p className="text-gray-600">Factual information about medications and inventory</p>
        </header>
        <main className="flex-1 min-h-0">
          <Chat />
        </main>
      </div>
    </div>
  )
}

export default App
