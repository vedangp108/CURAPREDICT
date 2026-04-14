import React, { useState, useEffect } from 'react';
import PageHeader from '../components/ui/PageHeader';
import { motion } from 'framer-motion';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Bar, Doughnut, Line } from 'react-chartjs-2';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

function Analytics() {
  const [isLoading, setIsLoading] = useState(true);

  // Simulated Analytics Data
  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 800);
    return () => clearTimeout(timer);
  }, []);

  const featureImportanceOptions = {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
      title: { display: false, text: 'Global Feature Impact on Malignancy' },
    },
    scales: {
      y: { beginAtZero: true }
    }
  };

  const featureImportanceData = {
    labels: ['Radius Mean', 'Texture Mean', 'Perimeter Mean', 'Area Mean', 'Smoothness Mean'],
    datasets: [
      {
        label: 'Average SHAP Impact (Magnitude)',
        data: [0.85, 0.42, 0.78, 0.65, 0.31],
        backgroundColor: 'rgba(13, 148, 136, 0.7)', // Teal 600
        borderColor: 'rgb(13, 148, 136)',
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  };

  const distributionOptions = {
    responsive: true,
    cutout: '70%',
    plugins: {
      legend: { position: 'bottom' }
    }
  };

  const distributionData = {
    labels: ['Benign', 'Malignant (Requires Review)'],
    datasets: [
      {
        data: [357, 212], // Actual Wisconsin breast cancer distribution
        backgroundColor: [
          'rgba(22, 163, 74, 0.8)', // Green
          'rgba(220, 38, 38, 0.8)', // Red
        ],
        borderColor: [
          'rgb(22, 163, 74)',
          'rgb(220, 38, 38)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const systemLoadOptions = {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
    },
    scales: {
      y: { beginAtZero: true, title: { display: true, text: 'Requests per Day' } }
    }
  };

  const systemLoadData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        fill: true,
        label: 'API Inferences',
        data: [120, 190, 150, 220, 310, 140, 90],
        borderColor: 'rgb(59, 130, 246)', // Blue
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4
      },
    ],
  };

  return (
    <div className="min-h-screen bg-gray-50 pt-24 pb-20">
      <div className="max-w-6xl mx-auto px-4">
        <PageHeader 
          title="Enterprise System Analytics" 
          subtitle="Real-time macro insights into our ResNet and Random Forest performance distributions."
        />

        {isLoading ? (
          <div className="flex justify-center items-center h-64 mt-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-teal-600"></div>
          </div>
        ) : (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-12 grid grid-cols-1 lg:grid-cols-3 gap-8"
          >
            {/* Main Feature Chart */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 lg:col-span-2">
              <h3 className="text-lg font-bold text-gray-800 mb-6">Global Feature Signatures (SHAP)</h3>
              <div className="h-72">
                <Bar options={featureImportanceOptions} data={featureImportanceData} />
              </div>
            </div>

            {/* Distribution Donut */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex flex-col">
              <h3 className="text-lg font-bold text-gray-800 mb-2">Historical Diagnoses</h3>
              <p className="text-sm text-gray-500 mb-6">Class distribution overview.</p>
              <div className="flex-grow flex items-center justify-center">
                <div className="w-64">
                  <Doughnut options={distributionOptions} data={distributionData} />
                </div>
              </div>
            </div>

            {/* System Load Line */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 lg:col-span-3">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-lg font-bold text-gray-800">System Load & Inference Volume</h3>
                <span className="px-3 py-1 bg-blue-50 text-blue-600 text-xs font-bold rounded-full border border-blue-100">Live</span>
              </div>
              <div className="h-64">
                <Line options={systemLoadOptions} data={systemLoadData} />
              </div>
            </div>
            
          </motion.div>
        )}
      </div>
    </div>
  );
}

export default Analytics;
