import React from 'react';
import Hero from '../components/layout/Hero';
import FeatureCard from '../components/features/FeatureCard';
import StatCard from '../components/stats/StatCard';
import { motion } from 'framer-motion';

const Home = () => {
  return (
    <div className="bg-white min-h-screen">
      <Hero />
      
      {/* Features Section */}
      <section className="py-32 bg-gray-50 relative overflow-hidden">
        {/* Abstract Medical Background Pattern */}
        <div className="absolute inset-0 opacity-[0.03] pointer-events-none" style={{ backgroundImage: 'url("data:image/svg+xml,%3Csvg width=\'60\' height=\'60\' viewBox=\'0 0 60 60\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cg fill=\'none\' fill-rule=\'evenodd\'%3E%3Cg fill=\'%23000000\' fill-opacity=\'1\'%3E%3Cpath d=\'M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z\'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")' }}></div>
        
        <div className="max-w-7xl mx-auto px-4 relative z-10">
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-20"
          >
            <h2 className="text-4xl md:text-5xl font-extrabold text-gray-900 mb-6 tracking-tight">Next-Generation <span className="text-teal-600">Oncology Diagnostics</span></h2>
            <p className="text-xl text-gray-500 max-w-3xl mx-auto font-medium">
              We empower medical professionals with dual-pipeline algorithmic screening. Rapid, highly accurate, and privacy-first analysis.
            </p>
          </motion.div>
          
          <div className="grid md:grid-cols-3 gap-10">
            <FeatureCard
              icon="brain"
              title="Tabular Tumor Metrics"
              description="Predict benign or malignant topological variances instantly using Random Forest modeling on cellular nucleus attributes."
            />
            <FeatureCard
              icon="microscope"
              title="DICOM Neural Assessment"
              description="Upload proprietary .dcm files to leverage PyTorch convolutional neural networks for visual structure anomaly detection."
            />
            <FeatureCard
              icon="heartbeat"
              title="Real-time GPU Inference"
              description="Our architecture bridges REST APIs directly to parallelized GPU tensors, delivering clinical insights in milliseconds."
            />
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-24 bg-white border-t border-gray-100">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-12 divide-y md:divide-y-0 md:divide-x divide-gray-200">
            <StatCard number="277GB" label="RSNA Image Pipeline" />
            <StatCard number="98.5%" label="Tabular Recall Rate" />
            <StatCard number="<50ms" label="Inference Latency" />
            <StatCard number="100%" label="HIPAA Pipeline Ready" />
          </div>
        </div>
      </section>

      {/* Premium Call to Action */}
      <section className="py-24 bg-teal-900 relative overflow-hidden">
        <div className="absolute inset-0 opacity-10 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-teal-400 via-teal-900 to-black"></div>
        <div className="max-w-4xl mx-auto px-4 text-center relative z-10">
          <h2 className="text-4xl font-bold text-white mb-8">Ready to enhance your clinical workflow?</h2>
          <p className="text-xl text-teal-100 mb-12 max-w-2xl mx-auto">
            Experience the synergy of classical Machine Learning and PyTorch Deep Learning converging into one secure platform.
          </p>
          <div className="flex justify-center space-x-6">
            <a href="/predict" className="px-8 py-4 bg-teal-500 hover:bg-teal-400 text-white rounded-full font-bold text-lg transition-all shadow-lg shadow-teal-500/30">
              Run Tabular Analysis
            </a>
            <a href="/predict-image" className="px-8 py-4 bg-white/10 hover:bg-white/20 text-white border border-white/20 rounded-full font-bold text-lg backdrop-blur-sm transition-all">
              Upload DICOM Scan
            </a>
          </div>
        </div>
      </section>

    </div>
  );
};

export default Home;