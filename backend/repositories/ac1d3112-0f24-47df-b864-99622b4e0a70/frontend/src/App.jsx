import { useState } from 'react'
import DebuggerApp from './Debuggerapp.jsx'
import './App.css'

function App() {
  const [count, setCount] = useState(0)

  return (
   <>
   <DebuggerApp/>
   </>
  )
}

export default App
