import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import PageHeader from '../components/ui/PageHeader';
import Button from '../components/ui/Button';

function ImagePredict() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const onDrop = useCallback((acceptedFiles) => {
    const selectedFile = acceptedFiles[0];
    if (selectedFile) {
      setFile(selectedFile);
      setResult(null);
      setError('');
      
      // Attempt to generate a local preview if it's a standard image.
      // DICOM (.dcm) files won't natively render in typical <img> tags,
      // but if the user uploads a jpeg/png, this will show it.
      if (selectedFile.type.startsWith('image/')) {
        const objectUrl = URL.URL.createObjectURL(selectedFile);
        setPreview(objectUrl);
      } else {
        setPreview('DICOM'); // Placeholder marker
      }
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/dicom': ['.dcm'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png']
    },
    maxFiles: 1
  });

  const handleAnalysis = async () => {
    if (!file) return;

    setLoading(true);
    setError('');
    
    // Build form data
    const formData = new FormData();
    formData.append('image', file);

    try {
      const response = await axios.post('http://localhost:8000/api/predict-image/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'An error occurred during medical imaging analysis.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="pt-24 min-h-screen bg-gray-50 pb-20">
      <div className="max-w-4xl mx-auto px-4">
        
        <PageHeader 
          title="DICOM Image Screening" 
          subtitle="Leverage neural networks to detect cancerous anomalies in radiography (.dcm, .jpg)."
        />

        <div className="mt-12 bg-white rounded-3xl shadow-xl shadow-teal-900/5 p-8 border border-gray-100">
          
          <div 
            {...getRootProps()} 
            className={`border-2 border-dashed rounded-2xl p-12 text-center transition-all cursor-pointer ${
              isDragActive ? 'border-teal-500 bg-teal-50' : 'border-gray-300 hover:border-teal-400 hover:bg-gray-50'
            }`}
          >
            <input {...getInputProps()} />
            
            <AnimatePresence mode="wait">
              {!file ? (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="flex flex-col items-center"
                >
                  <svg className="w-16 h-16 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  <p className="text-lg font-medium text-gray-700">Drag & drop your medical scan here</p>
                  <p className="text-sm text-gray-500 mt-2">Supports .DCM, .JPG, .PNG</p>
                </motion.div>
              ) : (
                <motion.div
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="flex flex-col items-center text-teal-700"
                >
                  {preview === 'DICOM' ? (
                    <div className="bg-teal-100 p-8 rounded-full mb-4">
                      <svg className="w-12 h-12 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    </div>
                  ) : (
                    <img src={preview} alt="Scan preview" className="h-32 object-contain rounded-lg shadow-sm border border-gray-200 mb-4" />
                  )}
                  <p className="font-semibold">{file.name}</p>
                  <p className="text-sm text-gray-500 opacity-80 mt-1">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                  <p className="text-xs mt-4 text-teal-600 underline">Click to swap file</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {error && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-6 p-4 bg-red-50 text-red-700 rounded-xl border border-red-100 flex items-center">
              <svg className="w-5 h-5 mr-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {error}
            </motion.div>
          )}

          <div className="mt-10 flex justify-end">
            <button
              onClick={handleAnalysis}
              disabled={!file || loading}
              className={`px-8 py-3 rounded-full font-bold shadow-lg transition-all duration-300 ${
                !file || loading 
                  ? 'bg-gray-200 text-gray-400 cursor-not-allowed' 
                  : 'bg-teal-600 text-white hover:bg-teal-700 hover:shadow-teal-500/30 hover:-translate-y-0.5'
              }`}
            >
              {loading ? (
                <div className="flex items-center space-x-2">
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Processing...</span>
                </div>
              ) : (
                'Run AI Analysis'
              )}
            </button>
          </div>

          {/* Result Section */}
          <AnimatePresence>
            {result && (
              <motion.div 
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="mt-12 p-8 bg-gray-50 rounded-2xl border border-gray-100"
              >
                <div className="flex items-center justify-between mb-8">
                  <h3 className="text-xl font-bold text-gray-800">Radiology AI Diagnosis</h3>
                  <span className={`px-4 py-1.5 rounded-full text-sm font-bold uppercase tracking-wider ${
                    result.diagnosis === 'Malignant' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                  }`}>
                    {result.diagnosis}
                  </span>
                </div>

                <div className="flex flex-col md:flex-row gap-6">
                  <div className="flex-1 bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
                    <p className="text-sm font-semibold text-gray-500 mb-1 uppercase tracking-wider">Confidence Score</p>
                    <div className="flex items-end space-x-2">
                      <span className={`text-4xl font-extrabold ${
                        result.diagnosis === 'Malignant' ? 'text-red-600' : 'text-green-600'
                      }`}>
                        {(result.probability * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex-1 bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
                    <p className="text-sm font-semibold text-gray-500 mb-2 uppercase tracking-wider">Clinical Insight</p>
                    <p className="text-gray-700 font-medium">
                      {result.diagnosis === 'Malignant' 
                        ? 'High morphological variance detected in imaging. Further specialist review strongly advised.'
                        : 'No highly indicative malignant structures detected in scan metrics.'}
                    </p>
                  </div>
                </div>

              </motion.div>
            )}
          </AnimatePresence>

        </div>
      </div>
    </div>
  );
}

export default ImagePredict;
