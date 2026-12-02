import {
  BrowserRouter,
  Navigate,
  Outlet,
  Route,
  Routes,
} from 'react-router-dom'

import Header from './components/layout/Header'

import Landing from './pages/Landing'
import Overview from './pages/Overview'
import Inference from './pages/Inference'
import Executions from './pages/Executions'
import Optimization from './pages/Optimization'

import './styles/tokens.css'
import './styles/landing.css'
import './styles/console.css'

function ConsoleLayout() {
  return (
    <div className="nr-console">
      <Header />

      <main className="nr-console-main">
        <Outlet />
      </main>

      <footer className="nr-console-footer">
        <span>NEUROROUTE / INTELLIGENCE IN MOTION</span>
        <span>ADAPTIVE INFERENCE ENGINE · V1.0</span>
      </footer>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />

        <Route element={<ConsoleLayout />}>
          <Route path="/studio" element={<Inference />} />

          <Route path="/overview" element={<Overview />} />

          <Route path="/executions" element={<Executions />} />

          <Route
            path="/optimization"
            element={<Optimization />}
          />

          <Route
            path="/inference"
            element={<Navigate to="/studio" replace />}
          />
        </Route>

        <Route
          path="*"
          element={<Navigate to="/" replace />}
        />
      </Routes>
    </BrowserRouter>
  )
}