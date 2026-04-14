import React, { useState } from 'react';
import axios from 'axios';
import PredictionForm from '../components/prediction/PredictionForm';
import PageHeader from '../components/ui/PageHeader';
import { motion, AnimatePresence } from 'framer-motion';

function Predict() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handlePrediction = async (formData) => {
    try {
      setIsLoading(true);
      setResult(null);
      setError(null);
      
      const payload = {
        radius_mean: parseFloat(formData.radius),
        texture_mean: parseFloat(formData.texture),
        perimeter_mean: parseFloat(formData.perimeter),
        area_mean: parseFloat(formData.area),
        smoothness_mean: parseFloat(formData.smoothness)
      };

      const response = await axios.post('http://localhost:8000/api/predict/', payload);
      setResult(response.data);
      
    } catch (err) {
      console.error('Prediction error:', err);
      let errorMessage = 'An error occurred during prediction. Please make sure the backend is running.';
      
      if (err.response && err.response.data && err.response.data.error) {
          errorMessage = err.response.data.error;
      }
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!result) return;
    try {
      const response = await axios.post('http://localhost:8000/api/export-report/', result, {
        responseType: 'blob', // Important for handling binary PDFs
      });
      
      // Create a URL for the blob
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'CuraPredict_EHR_Record.pdf');
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error("Failed to download PDF", err);
      alert("Failed to generate PDF report.");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pt-24 pb-20">
      <div className="max-w-4xl mx-auto px-4">
        
        <PageHeader 
          title="Tabular Clinical Analysis" 
          subtitle="Input Wisconsin breast cancer morphological cell metrics to determine malignancy probabilities visually via Random Forest."
        />

        <div className="mt-12 bg-white rounded-3xl shadow-xl shadow-teal-900/5 p-8 border border-gray-100">
          
          <PredictionForm onSubmit={handlePrediction} disabled={isLoading} />

          {isLoading && (
            <motion.div 
              initial={{ opacity: 0 }} animate={{ opacity: 1 }}
              className="mt-8 flex flex-col items-center justify-center text-teal-600"
            >
              <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-teal-600 mb-3"></div>
              <p className="font-medium animate-pulse">Calculating SHAP Probabilities...</p>
            </motion.div>
          )}

          {error && (
            <motion.div 
              initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}
              className="mt-8 p-4 bg-red-50 border border-red-100 text-red-700 rounded-xl"
            >
              {error}
            </motion.div>
          )}

          <AnimatePresence>
            {result && !error && (
              <motion.div 
                initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
                className="mt-12 p-8 bg-gray-50 rounded-2xl border border-gray-100"
              >
                  <div className="flex flex-col sm:flex-row items-center justify-between mb-8 gap-4">
                    <div className="flex flex-col space-y-2">
                       <div className="flex items-center space-x-4">
                         <h3 className="text-xl font-bold text-gray-800">Assessed Diagnosis</h3>
                         <span className={`px-4 py-1.5 rounded-full text-sm font-bold uppercase tracking-wider ${
                           result.prediction === 'Malignant' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                         }`}>
                           {result.prediction}
                         </span>
                       </div>
                       
                       {/* ENTERPRISE ADDITIONS: Confidence & Outlier Status */}
                       <div className="flex space-x-3 mt-2">
                         <span className={`px-3 py-1 rounded-md text-xs font-bold border ${result.confidence_level === 'High' ? 'bg-blue-50 border-blue-200 text-blue-700' : 'bg-yellow-50 border-yellow-200 text-yellow-700'}`}>
                           Confidence: {result.confidence_level}
                         </span>
                         <span className={`px-3 py-1 rounded-md text-xs font-bold border ${result.outlier_detected ? 'bg-rose-100 border-rose-300 text-rose-800 animate-pulse' : 'bg-emerald-50 border-emerald-200 text-emerald-700'}`}>
                           {result.outlier_detected ? '⚠️ OUTLIER DETECTED (Rare Profile)' : '✓ In-Distribution'}
                         </span>
                         <span className="px-3 py-1 rounded-md text-xs font-bold border bg-gray-50 border-gray-200 text-gray-700">
                           Rule: {result.risk_category}
                         </span>
                       </div>
                    </div>
                  
                  {/* Phase 1 Integration: PDF Export */}
                  <div className="flex flex-col items-end">
                    <button onClick={handleDownloadPDF} className="px-5 py-2.5 bg-gray-900 text-white hover:bg-gray-800 rounded-xl text-sm font-medium transition shadow-lg shadow-gray-900/20 flex items-center space-x-2">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                      <span>Download Clinical Report</span>
                    </button>
                    <span className="text-xs text-gray-400 mt-2 font-medium tracking-wide">Highly detailed PDF for EHR systems</span>
                  </div>
                </div>

                <div className="flex flex-col md:flex-row gap-6 mb-8">
                  <div className="flex-1 bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
                    <p className="text-sm font-semibold text-gray-500 mb-1 uppercase tracking-wider">Calibrated Confidence</p>
                    <div className="flex items-end space-x-2">
                      <span className={`text-5xl font-extrabold tracking-tighter ${
                        result.prediction === 'Malignant' ? 'text-red-600' : 'text-green-600'
                      }`}>
                        {(result.probability * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                  
                  <div className={`flex-1 p-6 rounded-xl border shadow-sm ${
                    result.prediction === 'Malignant' ? 'bg-red-50 border-red-100' : 'bg-green-50 border-green-100'
                  }`}>
                    <div className="flex items-center space-x-2 mb-2">
                      <svg className={`w-5 h-5 ${result.prediction === 'Malignant' ? 'text-red-500' : 'text-green-500'}`} fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                      <p className="text-sm font-bold text-gray-700 uppercase tracking-wider">Clinical Insight</p>
                    </div>
                    <p className={`font-medium ${result.prediction === 'Malignant' ? 'text-red-800' : 'text-green-800'}`}>
                      {result.outlier_detected ? "Warning: The patient's cellular metrics fall perfectly outside our typical clinical AI training distribution. Standard physiological rules may not apply. " : ""}
                      {result.prediction === 'Malignant' 
                        ? 'High pathological variance detected. Morphological markers are heavily indicative of malignancy. Immediate specialist action and biopsy are strongly recommended.'
                        : 'Cellular morphological structures appear stable and benign. No immediate pathological markers detected. Routine annual monitoring advised.'}
                    </p>
                    
                    {/* Add Generative AI Call to Action */}
                    <div className="mt-4 pt-4 border-t border-gray-200">
                      <button className="flex items-center space-x-2 text-sm font-semibold text-indigo-600 hover:text-indigo-800 transition">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"></path></svg>
                        <span>Ask AI Chat Specialist to explain this</span>
                      </button>
                    </div>
                  </div>
                </div>
                
                {/* Explainable AI Breakdowns */}
                {result.shap_values && (
                  <div className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm mt-6">
                    <div className="flex items-center justify-between mb-6">
                      <h4 className="text-sm font-bold text-gray-800 uppercase tracking-wider">Explainable AI (SHAP Impacts)</h4>
                      <span className="text-xs text-gray-400 bg-gray-100 px-2 py-1 rounded">Malignancy Force Indicators</span>
                    </div>
                    
                    <div className="space-y-5">
                      {Object.entries(result.shap_values)
                        .map(([feature, impact], idx) => {
                          const isMalignancyDriver = impact > 0;
                          // Normalize impact relative visual bar (naive normalization for UI simplicity)
                          const absImpact = Math.min(Math.abs(impact) * 40, 100); 
                          
                          return (
                            <div key={idx} className="relative">
                              <div className="flex justify-between text-sm mb-1 z-10 relative">
                                <span className="font-semibold text-gray-700">{feature.replace('_mean', ' Mean').toUpperCase()}</span>
                                <span className={`${isMalignancyDriver ? 'text-red-500' : 'text-green-500'} font-bold`}>
                                  {isMalignancyDriver ? '+' : ''}{impact.toFixed(3)}
                                </span>
                              </div>
                              
                              <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden flex">
                                {/* Center zero-point alignment */}
                                <div className="w-1/2 flex justify-end">
                                  {!isMalignancyDriver && (
                                    <div className="bg-green-400 h-full rounded-l-full transition-all" style={{ width: `${absImpact}%` }}></div>
                                  )}
                                </div>
                                <div className="w-px h-full bg-gray-300"></div>
                                <div className="w-1/2 flex justify-start">
                                  {isMalignancyDriver && (
                                    <div className="bg-red-400 h-full rounded-r-full transition-all" style={{ width: `${absImpact}%` }}></div>
                                  )}
                                </div>
                              </div>
                            </div>
                        )})}
                    </div>
                  </div>
                )}

              </motion.div>
            )}
          </AnimatePresence>

        </div>
      </div>
    </div>
  );
}

export default Predict;