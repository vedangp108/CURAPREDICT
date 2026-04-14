import React from 'react';
import { motion } from 'framer-motion';

function PageHeader({ title, subtitle }) {
  return (
    <motion.div 
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="text-center"
    >
      <h1 className="text-4xl md:text-5xl font-extrabold text-gray-900 tracking-tight">
        {title}
      </h1>
      {subtitle && (
        <p className="mt-4 text-xl text-gray-500 max-w-2xl mx-auto">
          {subtitle}
        </p>
      )}
    </motion.div>
  );
}

export default PageHeader;
