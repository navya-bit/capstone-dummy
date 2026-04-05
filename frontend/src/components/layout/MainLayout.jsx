import { Outlet } from 'react-router-dom'
import Header from './Header'

export default function MainLayout({ onNewSession }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      <Header onNewSession={onNewSession} />
      <div style={{ 
        display: 'flex', 
        flex: 1, 
        overflow: 'hidden',
        paddingTop: '52px',
      }}>
        <Outlet />
      </div>
    </div>
  )
}
