import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import Sidebar from './components/layout/Sidebar'
import Header from './components/layout/Header'

import Overview from './pages/Overview'
import Inference from './pages/Inference'
import Executions from './pages/Executions'
import Optimization from './pages/Optimization'

export default function App() {
  return (
    <BrowserRouter>

      <div className="min-h-screen flex flex-col md:flex-row">

        <Sidebar />

        <div className="flex-1 min-w-0">

          <Header />

          <main className="p-5 md:p-8">

            <Routes>

              <Route
                path="/"
                element={<Overview />}
              />

              <Route
                path="/inference"
                element={<Inference />}
              />

              <Route
                path="/executions"
                element={<Executions />}
              />

              <Route
                path="/optimization"
                element={<Optimization />}
              />

              <Route
                path="*"
                element={<Navigate to="/" replace />}
              />

            </Routes>

          </main>

        </div>

      </div>

    </BrowserRouter>
  )
}