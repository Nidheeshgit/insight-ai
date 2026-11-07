import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { datasetApi } from '../services/api';
import { useDatasetStore } from '../store/datasetStore';
import {
  UploadCloud,
  FileSpreadsheet,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  ShieldCheck,
  Table,
  Columns,
  Hash,
  Copy,
  Trash2,
} from 'lucide-react';
import type { Dataset } from '../types';

export const Upload: React.FC = () => {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [uploadedResult, setUploadedResult] = useState<Dataset | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const { addDataset, setActiveDataset } = useDatasetStore();
  const navigate = useNavigate();

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (file: File) => {
    setErrorMessage(null);
    setUploadedResult(null);

    const validExtensions = ['.csv', '.xlsx', '.xls'];
    const name = file.name.toLowerCase();
    const isValid = validExtensions.some((ext) => name.endsWith(ext));

    if (!isValid) {
      setErrorMessage('Please select a valid CSV or Excel file (.csv, .xlsx, .xls).');
      return;
    }

    if (file.size > 50 * 1024 * 1024) {
      setErrorMessage('File size exceeds the 50MB limit.');
      return;
    }

    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setIsUploading(true);
    setUploadProgress(15);
    setErrorMessage(null);

    const progressInterval = setInterval(() => {
      setUploadProgress((prev) => (prev < 90 ? prev + 15 : prev));
    }, 200);

    try {
      const res = await datasetApi.upload(selectedFile);
      clearInterval(progressInterval);
      setUploadProgress(100);

      const dataset = res.data;
      setUploadedResult(dataset);
      addDataset(dataset);
      setActiveDataset(dataset);
    } catch (err: unknown) {
      clearInterval(progressInterval);
      const msg = err instanceof Error ? err.message : 'Upload failed';
      setErrorMessage(msg);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      {/* Header */}
      <div>
        <h1 className="heading-lg text-navy">Upload Dataset</h1>
        <p className="text-navy/60 text-sm mt-1">
          Import your tabular business data for immediate automated profiling and AI conversation.
        </p>
      </div>

      {/* Drag & Drop Zone */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all ${
          isDragging
            ? 'border-coral bg-coral/5 scale-[1.01]'
            : 'border-beige hover:border-navy/40 bg-white/60 hover:bg-white'
        }`}
      >
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          accept=".csv,.xlsx,.xls"
          className="hidden"
        />

        <div className="w-16 h-16 rounded-2xl bg-beige/60 text-navy flex items-center justify-center mx-auto mb-4 group-hover:scale-105 transition-transform">
          <UploadCloud className="w-8 h-8" />
        </div>

        <h3 className="text-base font-semibold text-navy">
          {selectedFile ? selectedFile.name : 'Drag and drop your file here'}
        </h3>
        <p className="text-xs text-navy/50 mt-1 max-w-xs mx-auto">
          {selectedFile
            ? `${(selectedFile.size / (1024 * 1024)).toFixed(2)} MB • Ready to upload`
            : 'Supports CSV, XLSX, and XLS formats up to 50MB'}
        </p>

        {!selectedFile && (
          <button
            type="button"
            className="btn-outline text-xs mt-4 pointer-events-none"
          >
            Browse Files
          </button>
        )}
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <div className="p-4 bg-coral/10 border border-coral/30 rounded-xl flex items-center gap-3 text-coral text-sm animate-fade-in">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Progress & Upload Action */}
      {selectedFile && !uploadedResult && (
        <div className="card p-5 space-y-4 animate-fade-in">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-2">
              <FileSpreadsheet className="w-5 h-5 text-forest" />
              <span className="font-semibold text-navy">{selectedFile.name}</span>
            </div>
            <span className="text-xs text-navy/50">
              {(selectedFile.size / 1024).toFixed(1)} KB
            </span>
          </div>

          {isUploading && (
            <div className="space-y-1.5">
              <div className="w-full bg-beige/60 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-coral h-full transition-all duration-300 rounded-full"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <div className="text-[11px] text-navy/50 text-right">
                Processing & indexing with DuckDB... {uploadProgress}%
              </div>
            </div>
          )}

          <div className="flex items-center justify-end gap-3 pt-2">
            <button
              onClick={(e) => {
                e.stopPropagation();
                setSelectedFile(null);
                setErrorMessage(null);
              }}
              className="btn-ghost text-xs text-navy/60"
              disabled={isUploading}
            >
              Cancel
            </button>
            <button
              onClick={(e) => {
                e.stopPropagation();
                handleUpload();
              }}
              disabled={isUploading}
              className="btn-coral text-xs"
            >
              {isUploading ? 'Uploading...' : 'Confirm and Upload'}
            </button>
          </div>
        </div>
      )}

      {/* Post-Upload Summary & Preview */}
      {uploadedResult && (
        <div className="space-y-6 animate-slide-up">
          <div className="card p-6 border-forest/30 bg-forest/5 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-forest font-semibold text-sm">
                <CheckCircle2 className="w-5 h-5 text-forest" />
                <span>Dataset registered & ready for intelligence</span>
              </div>
              <button
                onClick={() => {
                  setActiveDataset(uploadedResult);
                  navigate('/analyst');
                }}
                className="btn-coral text-xs flex items-center gap-2 shadow-md"
              >
                <span>Launch AI Analyst</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>

            {/* Quick Metrics */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
              <div className="bg-white p-3 rounded-xl border border-beige">
                <div className="text-label">Rows</div>
                <div className="text-xl font-bold text-navy mt-0.5">
                  {uploadedResult.rows.toLocaleString()}
                </div>
              </div>
              <div className="bg-white p-3 rounded-xl border border-beige">
                <div className="text-label">Columns</div>
                <div className="text-xl font-bold text-navy mt-0.5">
                  {uploadedResult.columns}
                </div>
              </div>
              <div className="bg-white p-3 rounded-xl border border-beige">
                <div className="text-label">Missing Values</div>
                <div className="text-xl font-bold text-navy mt-0.5">
                  {uploadedResult.missing_values}
                </div>
              </div>
              <div className="bg-white p-3 rounded-xl border border-beige">
                <div className="text-label">Quality Score</div>
                <div className="text-xl font-bold text-forest mt-0.5">
                  {uploadedResult.quality_score}%
                </div>
              </div>
            </div>
          </div>

          {/* Dataset Preview Table */}
          {uploadedResult.preview && uploadedResult.preview.length > 0 && (
            <div className="card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="heading-sm text-navy flex items-center gap-2">
                  <Table className="w-4 h-4 text-navy/60" />
                  <span>Dataset Preview (Top {uploadedResult.preview.length} rows)</span>
                </h3>
                <span className="text-xs text-navy/40">Read-only preview</span>
              </div>

              <div className="overflow-x-auto border border-beige rounded-lg max-h-72">
                <table className="w-full text-left text-xs">
                  <thead className="bg-beige/40 text-navy font-semibold sticky top-0 border-b border-beige">
                    <tr>
                      {uploadedResult.column_names.map((col) => (
                        <th key={col} className="p-2.5 whitespace-nowrap">
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-beige/60">
                    {uploadedResult.preview.map((row, idx) => (
                      <tr key={idx} className="hover:bg-beige/10">
                        {uploadedResult.column_names.map((col) => (
                          <td key={col} className="p-2.5 whitespace-nowrap text-navy/80">
                            {row[col] !== null && row[col] !== undefined
                              ? String(row[col])
                              : <span className="text-navy/30 italic">null</span>}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
