import { useState, useEffect } from 'react'
import { uploadDocument, listDocuments, deleteDocument } from '../services/api'

export default function DocumentUpload() {
  const [documents, setDocuments] = useState([])
  const [file, setFile] = useState(null)
  const [description, setDescription] = useState('')
  const [uploading, setUploading] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      setLoading(true)
      const response = await listDocuments()
      setDocuments(response.data.documents || [])
      setError(null)
    } catch (err) {
      setError('Failed to load documents')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleFileSelect = (e) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png', 'text/plain']
      if (!allowedTypes.includes(selectedFile.type)) {
        setError('File type not allowed. Please upload PDF, JPG, PNG, or TXT')
        setFile(null)
      } else {
        setFile(selectedFile)
        setError(null)
      }
    }
  }

  const handleUpload = async (e) => {
    e.preventDefault()

    if (!file) {
      setError('Please select a file')
      return
    }

    try {
      setUploading(true)
      await uploadDocument(file, description)
      setFile(null)
      setDescription('')
      await loadDocuments()
      setError(null)
    } catch (err) {
      setError('Failed to upload document')
      console.error(err)
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (docId) => {
    if (confirm('Are you sure you want to delete this document?')) {
      try {
        await deleteDocument(docId)
        await loadDocuments()
      } catch (err) {
        setError('Failed to delete document')
        console.error(err)
      }
    }
  }

  return (
    <div className="documents-container">
      <div className="documents-header">
        <h2>Medical Documents</h2>
        <p>Upload medical records for Claude to reference in health analysis</p>
      </div>

      {error && <div className="error-message">{error}</div>}

      <form onSubmit={handleUpload} className="upload-form">
        <div className="form-group">
          <label htmlFor="file-input">Select File</label>
          <input
            id="file-input"
            type="file"
            onChange={handleFileSelect}
            disabled={uploading}
            accept=".pdf,.jpg,.jpeg,.png,.txt"
          />
          {file && <p className="file-selected">{file.name}</p>}
        </div>

        <div className="form-group">
          <label htmlFor="description">Description (optional)</label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g., Blood test results from April 2026"
            disabled={uploading}
            rows="3"
          />
        </div>

        <button type="submit" disabled={uploading || !file} className="upload-btn">
          {uploading ? 'Uploading...' : 'Upload Document'}
        </button>
      </form>

      <div className="documents-list">
        <h3>Your Documents ({documents.length})</h3>
        {loading ? (
          <p>Loading documents...</p>
        ) : documents.length === 0 ? (
          <p className="empty-state">No documents uploaded yet</p>
        ) : (
          <div className="documents-grid">
            {documents.map(doc => (
              <div key={doc.document_id} className="document-card">
                <div className="document-info">
                  <h4>{doc.file_name}</h4>
                  {doc.description && <p>{doc.description}</p>}
                  <span className="upload-date">
                    {new Date(doc.uploaded_at).toLocaleDateString()}
                  </span>
                </div>
                <button
                  onClick={() => handleDelete(doc.document_id)}
                  className="delete-btn"
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
