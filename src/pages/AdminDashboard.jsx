import React, { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import PageHeader from '../components/ui/PageHeader';

function AdminDashboard() {
  const { user } = useContext(AuthContext);

  return (
    <div className="min-h-screen bg-gray-50 pt-24 pb-20">
      <div className="max-w-7xl mx-auto px-4">
        <PageHeader 
          title="System Administration" 
          subtitle={`Admin Root Access: ${user?.username}`}
        />

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mt-12">
            <div className="lg:col-span-1 space-y-6">
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                    <h3 className="font-bold mb-4 text-gray-800">Quick Actions</h3>
                    <div className="space-y-2 flex flex-col">
                        <button className="text-left px-4 py-3 bg-gray-50 hover:bg-gray-100 rounded-lg text-sm font-semibold text-gray-700 transition">Manage Users</button>
                        <button className="text-left px-4 py-3 bg-gray-50 hover:bg-gray-100 rounded-lg text-sm font-semibold text-gray-700 transition">API Rate Limits</button>
                        <button className="text-left px-4 py-3 bg-gray-50 hover:bg-gray-100 rounded-lg text-sm font-semibold text-gray-700 transition">Force ML Retrain</button>
                    </div>
                </div>
            </div>

            <div className="lg:col-span-3 space-y-6">
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                    <div className="flex justify-between items-center mb-6">
                        <h3 className="font-bold text-gray-800">ML Drift & System Pulse</h3>
                        <span className="flex items-center space-x-2 text-sm text-green-600 bg-green-50 px-3 py-1 rounded-full font-bold">
                            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                            <span>System Healthy</span>
                        </span>
                    </div>

                    <div className="grid grid-cols-3 gap-4">
                        <div className="border border-gray-100 rounded-lg p-4">
                            <p className="text-xs font-bold text-gray-500 uppercase">Avg API Latency</p>
                            <p className="text-2xl font-bold mt-1 text-gray-900">42ms</p>
                        </div>
                        <div className="border border-gray-100 rounded-lg p-4">
                            <p className="text-xs font-bold text-gray-500 uppercase">Outlier Detection Rate</p>
                            <p className="text-2xl font-bold mt-1 text-gray-900">3.4%</p>
                        </div>
                        <div className="border border-gray-100 rounded-lg p-4">
                            <p className="text-xs font-bold text-gray-500 uppercase">Active Doctors</p>
                            <p className="text-2xl font-bold mt-1 text-gray-900">2</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
      </div>
    </div>
  );
}

export default AdminDashboard;
