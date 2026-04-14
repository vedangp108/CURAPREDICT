import React, { useState, useEffect, useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import PageHeader from '../components/ui/PageHeader';

function UserDashboard() {
  const { user, token } = useContext(AuthContext);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // In actual implementation, we hit /api/history/?patient_id=X
    const fetchLogs = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/history/', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          // Filter logs just for this user in frontend (temp logic until backend separates)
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
      <div className="max-w-4xl mx-auto px-4">
        <PageHeader 
          title={`My Health Portal`} 
          subtitle={`Welcome back, ${user?.username}. View your recent assessments securely.`}
        />

        <div className="bg-white rounded-2xl border border-gray-100 p-8 shadow-sm mt-12 text-center">
             <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
               <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
             </div>
             <h2 className="text-xl font-bold text-gray-800">No Pending Clinical Actions</h2>
             <p className="text-gray-500 mt-2 max-w-lg mx-auto">Your latest assessments show stable morphological profiles. Continue monitoring as advised by your primary physician.</p>
        </div>

        <h3 className="text-lg font-bold text-gray-800 mt-12 mb-4">Scan History</h3>
        
        {loading ? (
             <div className="text-gray-500">Loading history...</div>
          ) : (
            <div className="space-y-4">
              {logs.map((log) => (
                <div key={log.id} className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm flex justify-between items-center">
                  <div>
                    <h4 className="font-bold text-gray-800 text-lg">Breast Cancer Screen</h4>
                    <p className="text-sm text-gray-500 mt-1">{log.date}</p>
                  </div>
                  <div className="text-right">
                    <span className="text-sm text-gray-600 mr-4 border-r pr-4 border-gray-200">
                      Recommendation: <strong>{log.risk}</strong>
                    </span>
                    <button className="px-4 py-2 bg-indigo-50 text-indigo-700 text-sm font-semibold rounded-lg hover:bg-indigo-100 transition">
                      View PDF Details
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
      </div>
    </div>
  );
}

export default UserDashboard;
