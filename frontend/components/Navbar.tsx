'use client';

import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { FileText, LogOut, Shield, LayoutDashboard } from 'lucide-react';

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();

  return (
    <nav className="bg-primary text-white shadow-lg sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16 items-center">
          <Link href="/" className="flex items-center gap-2 font-bold text-xl">
            <FileText className="w-6 h-6 text-accent" />
            <span>Legal Simplifier</span>
          </Link>

          <div className="flex items-center gap-4">
            {user ? (
              <>
                <Link
                  href="/dashboard"
                  className="flex items-center gap-1 hover:text-accent transition-colors text-sm"
                >
                  <LayoutDashboard className="w-4 h-4" />
                  Dashboard
                </Link>
                {isAdmin && (
                  <Link
                    href="/admin"
                    className="flex items-center gap-1 hover:text-accent transition-colors text-sm"
                  >
                    <Shield className="w-4 h-4" />
                    Admin
                  </Link>
                )}
                <span className="text-gray-300 text-sm">{user.full_name}</span>
                <button
                  onClick={logout}
                  className="flex items-center gap-1 bg-red-600 hover:bg-red-700 px-3 py-1.5 rounded-lg text-sm transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  href="/login"
                  className="hover:text-accent transition-colors text-sm"
                >
                  Login
                </Link>
                <Link
                  href="/register"
                  className="bg-accent text-primary px-4 py-1.5 rounded-lg font-medium text-sm hover:bg-yellow-400 transition-colors"
                >
                  Sign Up
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
