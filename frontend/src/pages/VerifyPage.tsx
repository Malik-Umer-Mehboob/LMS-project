import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../api/client'

export default function VerifyPage() {
  const { serial } = useParams()
  const [result, setResult] = useState<{ holder_name: string; course_title: string; is_valid: boolean } | null>(null)

  useEffect(() => {
    if (serial) api.verify(serial).then(setResult).catch(() => setResult(null))
  }, [serial])

  return (
    <div className="min-h-screen flex items-center justify-center bg-base-200 p-4">
      <div className="card bg-base-100 shadow-xl max-w-md w-full text-center">
        <div className="card-body">
          <h1 className="text-2xl font-bold">Certificate Verification</h1>
          {result ? (
            <>
              <div className={`text-6xl my-4 ${result.is_valid ? 'text-success' : 'text-error'}`}>
                {result.is_valid ? '✓' : '✗'}
              </div>
              <p className="font-semibold">{result.holder_name}</p>
              <p>{result.course_title}</p>
              <p className="text-sm text-base-content/60">Serial: {serial}</p>
            </>
          ) : (
            <p>Loading or not found...</p>
          )}
        </div>
      </div>
    </div>
  )
}
