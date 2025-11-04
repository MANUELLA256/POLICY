export default function App() {
  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      alignItems: 'center', 
      justifyContent: 'center', 
      minHeight: '100vh',
      fontFamily: 'system-ui, -apple-system, sans-serif',
      backgroundColor: '#f0f4f8',
      padding: '2rem'
    }}>
      <div style={{ 
        maxWidth: '600px', 
        backgroundColor: 'white', 
        padding: '3rem', 
        borderRadius: '12px',
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
        textAlign: 'center'
      }}>
        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🏦</div>
        <h1 style={{ fontSize: '2rem', color: '#1e3a8a', marginBottom: '1rem' }}>ConfirmBank Policy Management</h1>
        <p style={{ fontSize: '1.125rem', color: '#64748b', marginBottom: '2rem' }}>
          This application has been converted to Django/Python with Bootstrap.
        </p>
        <div style={{ 
          backgroundColor: '#eff6ff', 
          padding: '1.5rem', 
          borderRadius: '8px',
          borderLeft: '4px solid #1e3a8a',
          marginBottom: '2rem'
        }}>
          <h2 style={{ fontSize: '1.25rem', color: '#1e3a8a', marginBottom: '0.5rem' }}>To run the Django application:</h2>
          <ol style={{ textAlign: 'left', color: '#475569', lineHeight: '1.8' }}>
            <li>Open terminal in the project root directory</li>
            <li>Run: <code style={{ backgroundColor: '#e2e8f0', padding: '0.25rem 0.5rem', borderRadius: '4px' }}>python manage.py runserver</code></li>
            <li>Visit: <a href="http://127.0.0.1:8000/" style={{ color: '#1e3a8a' }}>http://127.0.0.1:8000/</a></li>
          </ol>
        </div>
        <p style={{ fontSize: '0.875rem', color: '#94a3b8' }}>
          The Django version includes all three modules: Policy Management, Attestations, and Obligations
        </p>
      </div>
    </div>
  );
}
