'use client';

import { useAuth } from '@/lib/auth';
import { useRouter } from 'next/navigation';
import { useEffect, ReactNode } from 'react';
import { Loader2 } from 'lucide-react';

interface RoleGuardProps {
  children: ReactNode;
  requiredRole?: 'user' | 'admin';
}

export default function RoleGuard({ children, requiredRole = 'user' }: RoleGuardProps) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.push('/login');
    }
    if (!loading && user && requiredRole === 'admin' && user.role !== 'admin') {
      router.push('/dashboard');
    }
  }, [user, loading, requiredRole, router]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="w-8 h-8 animate-spin text-accent" />
      </div>
    );
  }

  if (!user) return null;
  if (requiredRole === 'admin' && user.role !== 'admin') return null;

  return <>{children}</>;
}
