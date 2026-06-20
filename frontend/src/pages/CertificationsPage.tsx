import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { downloadWithAuth } from '../utils/download'

export default function CertificationsPage() {
  const [platform, setPlatform] = useState<{ id: string; serial_number: string; course_title: string; issued_at: string }[]>([])
  const [external, setExternal] = useState<{ id: string; name: string; issuer: string; status_color: string }[]>([])

  useEffect(() => {
    api.myCertificates().then(setPlatform)
    api.externalCerts().then(setExternal)
  }, [])

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Certificates</h1>
      <h2 className="text-xl font-semibold mb-4">Course certificates</h2>
      <div className="grid md:grid-cols-2 gap-4 mb-8">
        {platform.map((c) => (
          <div key={c.id} className="card bg-base-100 shadow">
            <div className="card-body">
              <h3 className="card-title text-lg">{c.course_title}</h3>
              <p className="text-sm">Serial: {c.serial_number}</p>
              <p className="text-sm text-base-content/60">{new Date(c.issued_at).toLocaleDateString()}</p>
              <div className="card-actions">
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => downloadWithAuth(`/api/v1/certificates/${c.id}/download`, `${c.serial_number}.pdf`)}
                >
                  Download PDF
                </button>
                <Link className="btn btn-outline btn-sm" to={`/verify/${c.serial_number}`}>Verify</Link>
              </div>
            </div>
          </div>
        ))}
        {platform.length === 0 && <p className="text-base-content/60">Complete a course to earn a certificate.</p>}
      </div>
      <h2 className="text-xl font-semibold mb-4">External certifications</h2>
      <div className="grid md:grid-cols-2 gap-4">
        {external.map((c) => (
          <div key={c.id} className={`card bg-base-100 shadow border-l-4 ${c.status_color === 'red' ? 'border-error' : c.status_color === 'yellow' ? 'border-warning' : 'border-success'}`}>
            <div className="card-body">
              <h3 className="font-semibold">{c.name}</h3>
              <p className="text-sm">{c.issuer}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
