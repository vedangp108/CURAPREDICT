import React from 'react';
import { motion } from 'framer-motion';

const PredictionResult = ({ result }) => {
  if (!result) return null;

  const isError = result.error;
  
  // result structure from API: 
  // { prediction: "Malignant" | "Benign", probability: float, confidence: "High"|"Medium"|"Low", important_features: [...] }

  let diagnosis = "";
  let message = "";
  if (!isError) {
      if (result.prediction === "Malignant") {
          diagnosis = "Model indicates higher likelihood of Malignancy.";
          message = "Please consult a healthcare professional for a complete medical evaluation.";
      } else {
          diagnosis = "Model indicates Benign profile based on these specific metrics.";
          message = "Continue regular checkups. Consult a doctor for any concerns.";
      }
  }

  const getResultStyles = () => {
    if (isError) return 'bg-red-50 border border-red-200 text-red-800';
    return result.prediction === 'Benign' 
      ? 'bg-green-50 border border-green-200 text-green-800' 
      : 'bg-yellow-50 border border-yellow-200 text-yellow-800';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`mt-8 p-6 rounded-lg ${getResultStyles()}`}
    >
      <h3 className="text-xl font-bold mb-4">Analysis Result</h3>
      
      {isError ? (
        <p className="font-semibold">{result.error}</p>
      ) : (
        <div className="space-y-4">
            <p className="text-lg font-semibold">{diagnosis}</p>
            <p className="text-sm">{message}</p>
            
            <div className="bg-white bg-opacity-60 p-4 rounded-lg mt-4 shadow-sm border border-opacity-20 border-black">
                <h4 className="font-bold mb-2">Metrics Details:</h4>
                <p><strong>Predicted Class:</strong> {result.prediction}</p>
                <p><strong>Model Confidence:</strong> {result.confidence}</p>
                <p><strong>Estimated Probability:</strong> {(result.probability * 100).toFixed(2)}%</p>
                
                {result.important_features && result.important_features.length > 0 && (
                    <div className="mt-4">
                        <h4 className="font-bold mb-2">Top Contributing Factors:</h4>
                        <ul className="list-disc pl-5">
                            {result.important_features.map((feature, idx) => (
                                <li key={idx}>
                                    {feature.name} (Impact: {feature.relative_impact.toFixed(4)})
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>
        </div>
      )}
      
      <div className="mt-6 p-4 bg-white bg-opacity-70 rounded-lg border border-gray-200 text-sm text-gray-700">
        <p>
          <strong>Important Note:</strong> This is a preliminary screening tool powered by a machine learning model, NOT a definitive medical diagnosis. It should only be used for educational purposes or to assist trained medical staff.
        </p>
      </div>
    </motion.div>
  );
};

export default PredictionResult;