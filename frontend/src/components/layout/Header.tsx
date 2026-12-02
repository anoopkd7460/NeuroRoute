import { useEffect, useState } from 'react'

import {
  Activity,
  ArrowUpRight,
  BrainCircuit,
  History,
  LayoutDashboard,
} from 'lucide-react'

import { Link, NavLink } from 'react-router-dom'

import BrandLogo from '../branding/BrandLogo'

import { getHealth } from '../../services/api'

const navigation = [
  {
    label: 'Studio',
    path: '/studio',
    icon: BrainCircuit,
  },
  {
    label: 'Analytics',
    path: '/overview',
    icon: LayoutDashboard,
  },
  {
    label: 'History',
    path: '/executions',
    icon: History,
  },
  {
    label: 'Models',
    path: '/optimization',
    icon: Activity,
  },
]

type HealthStatus = 'checking' | 'online' | 'offline'

export default function Header() {
  const [status, setStatus] =
    useState<HealthStatus>('checking')

  useEffect(() => {
    let active = true

    async function checkHealth() {
      try {
        const response = await getHealth()

        if (active) {
          setStatus(
            response.status === 'healthy'
              ? 'online'
              : 'offline',
          )
        }
      } catch {
        if (active) {
          setStatus('offline')
        }
      }
    }

    void checkHealth()

    const interval = window.setInterval(
      checkHealth,
      30000,
    )

    return () => {
      active = false
      window.clearInterval(interval)
    }
  }, [])

  return (
    <div className="nr-console-header-wrap">
      <header className="nr-console-header">
        <Link
          to="/"
          className="nr-console-brand"
          aria-label="NeuroRoute homepage"
        >
          <BrandLogo />
        </Link>

        <nav
          className="nr-console-nav"
          aria-label="Application navigation"
        >
          {navigation.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              className={({ isActive }) =>
                `nr-console-nav-link ${
                  isActive ? 'is-active' : ''
                }`
              }
            >
              <Icon size={16} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="nr-console-header-end">
          <div
            className={`nr-health nr-health-${status}`}
            role="status"
          >
            <span />

            {status === 'online'
              ? 'Engine online'
              : status === 'offline'
                ? 'Engine offline'
                : 'Connecting'}
          </div>

          <Link
            to="/"
            className="nr-home-link"
            title="Return to website"
            aria-label="Return to website"
          >
            <ArrowUpRight size={18} />
          </Link>
        </div>
      </header>
    </div>
  )
}