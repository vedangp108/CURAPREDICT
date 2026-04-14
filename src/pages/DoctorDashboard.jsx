import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import PageHeader from '../components/ui/PageHeader';

function DoctorDashboard() {
  const { user, token } = useContext(AuthContext);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // In a real app we would hit an endpoint specifically for the doctor's patients. Here we leverage history as an example.
    const fetchLogs = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/history/', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setLogs(data.history);
        }
      } catch (err) {
        console.error("Dashboard failed to load", err);
      }
      setLoading(false);
    };
    fetchLogs();
  }, [token]);

  return (
    <div className="min-h-screen bg-gray-50 pt-24 pb-20">
      <div className="max-w-7xl mx-auto px-4">
        <PageHeader 
          title={`Clinical Command Center`} 
          subtitle={`Welcome, Dr. ${user?.username} • Oncology Department`}
        />

        {/* Dashboard KPIs */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8 mb-12">
           <div className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
             <p className="text-gray-500 text-sm font-semibold uppercase tracking-wide">Total Assessments</p>
             <p className="text-3xl font-extrabold text-gray-900 mt-2">{logs.length}</p>
           </div>
           <div className="bg-red-50 p-6 rounded-xl border border-red-100 shadow-sm">
             <p className="text-red-700 text-sm font-semibold uppercase tracking-wide">High Risk Cases Flagged</p>
             <p className="text-3xl font-extrabold text-red-900 mt-2">
               {logs.filter(l => l.risk.includes('Critical') || l.risk.includes('Moderate')).length}
             </p>
           </div>
           <div className="bg-yellow-50 p-6 rounded-xl border border-yellow-100 shadow-sm">
             <p className="text-yellow-700 text-sm font-semibold uppercase tracking-wide">System Isolation Anomaly Flags</p>
             <p className="text-3xl font-extrabold text-yellow-900 mt-2">
               {logs.filter(l => l.outlier_detected === true).length || 0}
             </p>
           </div>
        </div>

        {/* Patient Table */}
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm mt-8">
          <div className="px-6 py-4 border-b border-gray-200 bg-gray-50 flex justify-between items-center">
             <h3 className="text-lg font-bold text-gray-800">Recent Patient Inferences</h3>
             <button className="text-sm font-medium text-teal-600 hover:text-teal-800">View All Patients</button>
          </div>
          {loading ? (
             <div className="p-12 text-center text-gray-500">Loading clinical records...</div>
          ) : (
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-white">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Log ID</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Prediction</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Machine Confidence</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status Rule</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-100">
                {logs.map((log) => (
                  <tr key={log.id} className="hover:bg-gray-50 transition">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-500">#{log.id}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{log.date}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                        log.prediction === 'Malignant' ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
                      }`}>
                        {log.prediction}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{log.confidence}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{log.risk}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}

export default DoctorDashboard;
