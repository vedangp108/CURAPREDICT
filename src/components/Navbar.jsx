import React, { useState, useEffect, useContext } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { AuthContext } from '../context/AuthContext';

function Navbar() {
  const [isOpen, setIsOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useContext(AuthContext);

  useEffect(() => {
    const handleScroll = () => setIsScrolled(window.scrollY > 20);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const getDashboardPath = () => {
    if (!user) return '/login';
    if (user.role === 'Admin') return '/admin-dashboard';
    if (user.role === 'Doctor') return '/doctor-dashboard';
    return '/user-dashboard'; // Default
  };

  return (
    <nav className={`fixed w-full z-50 transition-all duration-500 ease-in-out ${
      isScrolled 
        ? 'bg-white/80 backdrop-blur-lg border-b border-gray-200/50 shadow-sm py-3' 
        : 'bg-transparent py-5'
    }`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center">
          
          {/* Logo Section */}
          <Link to="/" className="flex items-center space-x-3 group text-indigo-700">
            <svg className="w-8 h-8 text-teal-500 transition-transform group-hover:scale-110" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
            </svg>
            <span className={`text-2xl font-extrabold tracking-tight ${isScrolled ? 'text-gray-900' : 'text-gray-800'}`}>
              Cura<span className="text-teal-600">Predict</span>
            </span>
          </Link>
          
          {/* Desktop Menu */}
          <div className="hidden md:flex items-center space-x-1">
            <NavLink to="/" active={location.pathname === '/'} scrolled={isScrolled}>Home</NavLink>
            <NavLink to="/predict" active={location.pathname === '/predict'} scrolled={isScrolled}>Diagnostics</NavLink>
            <NavLink to="/analytics" active={location.pathname === '/analytics'} scrolled={isScrolled}>Analytics</NavLink>
            
            {user ? (
               <>
                 <NavLink to={getDashboardPath()} active={location.pathname.includes('dashboard')} scrolled={isScrolled}>
                   {user.role} Dashboard
                 </NavLink>
                 <button onClick={handleLogout} className={`px-4 py-2 font-medium transition-all ${isScrolled ? 'text-gray-600 hover:text-red-600' : 'text-gray-700 hover:text-red-500'}`}>
                   Logout System
                 </button>
               </>
            ) : (
               <NavLink to="/login" active={location.pathname === '/login'} scrolled={isScrolled}>Clinical Login</NavLink>
            )}
            
            <div className="pl-4">
              <Link to="/predict">
                <button className={`px-5 py-2.5 rounded-full font-medium transition-all duration-300 shadow-md ${
                  isScrolled ? 'bg-teal-600 hover:bg-teal-700 text-white shadow-teal-500/30 font-semibold' : 'bg-white text-teal-700 hover:bg-gray-50 border border-transparent hover:border-gray-200'
                }`}>
                  Start Screening
                </button>
              </Link>
            </div>
          </div>

          {/* Mobile Menu Button */}
          <div className="md:hidden flex items-center">
            <button 
              onClick={() => setIsOpen(!isOpen)}
              className={`p-2 rounded-lg transition-colors focus:ring-2 focus:ring-teal-500/50 ${isScrolled ? 'text-gray-700 hover:bg-gray-100' : 'text-gray-800 hover:bg-white/20'}`}
            >
              <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                {isOpen ? (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                ) : (
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                )}
              </svg>
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu Overlay */}
      <AnimatePresence>
        {isOpen && (
          <motion.div 
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="md:hidden bg-white border-t border-gray-100 shadow-xl overflow-hidden"
          >
            <div className="px-4 pt-2 pb-6 space-y-1">
              <MobileNavLink to="/" onClick={() => setIsOpen(false)} active={location.pathname === '/'}>Home</MobileNavLink>
              <MobileNavLink to="/predict" onClick={() => setIsOpen(false)} active={location.pathname === '/predict'}>Diagnostics</MobileNavLink>
              <MobileNavLink to="/analytics" onClick={() => setIsOpen(false)} active={location.pathname === '/analytics'}>Analytics</MobileNavLink>
              
              {user ? (
                 <>
                   <MobileNavLink to={getDashboardPath()} onClick={() => setIsOpen(false)} active={location.pathname.includes('dashboard')}>{user.role} Dashboard</MobileNavLink>
                   <button onClick={() => { handleLogout(); setIsOpen(false); }} className="block w-full text-left py-3 px-4 rounded-xl text-base font-medium text-red-600 hover:bg-red-50">Logout System</button>
                 </>
              ) : (
                 <MobileNavLink to="/login" onClick={() => setIsOpen(false)} active={location.pathname === '/login'}>Clinical Login</MobileNavLink>
              )}

              <div className="pt-4">
                <Link to="/predict" onClick={() => setIsOpen(false)}>
                  <button className="w-full px-5 py-3 rounded-xl font-semibold bg-teal-600 text-white shadow-lg shadow-teal-500/30 active:scale-[0.98] transition-transform">
                    Start Screening
                  </button>
                </Link>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </nav>
  );
}

const NavLink = ({ to, children, active, scrolled }) => (
  <Link
    to={to}
    className={`px-4 py-2 rounded-full font-medium transition-all duration-200 ${
      active 
        ? 'bg-teal-50 text-teal-700' 
        : scrolled 
          ? 'text-gray-600 hover:text-gray-900 hover:bg-gray-50' 
          : 'text-gray-700 hover:text-gray-900 hover:bg-white/50'
    }`}
  >
    {children}
  </Link>
);

const MobileNavLink = ({ to, children, onClick, active }) => (
  <Link
    to={to}
    className={`block py-3 px-4 rounded-xl text-base font-medium transition-colors ${
      active ? 'bg-teal-50 text-teal-700' : 'text-gray-700 hover:bg-gray-50'
    }`}
    onClick={onClick}
  >
    {children}
  </Link>
);

export default Navbar;