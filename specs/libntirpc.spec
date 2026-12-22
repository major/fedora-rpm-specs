
#%%global		dev rc3

Name:		libntirpc
Version:	16.0
Release:	1%{?dev:%{dev}}%{?dist}
Summary:	New Transport Independent RPC Library
License:	BSD-3-Clause
Url:		https://github.com/nfs-ganesha/ntirpc

%global prometh_ver_long	48d09c45ee6deb90e02579b03037740e1c01fd27
%global prometh_ver_short	48d09c45
Source0:	https://github.com/nfs-ganesha/ntirpc/archive/v%{version}/ntirpc-%{version}%{?dev:%{dev}}.tar.gz
Source1:	https://github.com/biaks/prometheus-cpp-lite/archive/%{prometh_ver_long}/prometheus-cpp-lite-%{prometh_ver_short}.tar.gz

BuildRequires:	cmake gcc gcc-c++
%ifarch x86_64 aarch64
BuildRequires:	mold
%endif
BuildRequires:	librdmacm
BuildRequires:	rdma-core-devel
BuildRequires:	krb5-devel
BuildRequires:	userspace-rcu-devel
BuildRequires:	openssl-devel
# libtirpc has /etc/netconfig, most machines probably have it anyway
# for NFS client
Requires:	libtirpc

%description
This package contains a new implementation of the original libtirpc, 
transport-independent RPC (TI-RPC) library for NFS-Ganesha. It has
the following features not found in libtirpc:
 1. Bi-directional operation
 2. Full-duplex operation on the TCP (vc) transport
 3. Thread-safe operating modes
 3.1 new locking primitives and lock callouts (interface change)
 3.2 stateless send/recv on the TCP transport (interface change)
 4. Flexible server integration support
 5. Event channels (remove static arrays of xprt handles, new EPOLL/KEVENT
    integration)

%package devel
Summary:	Development headers for %{name}
Requires:	%{name}%{?_isa} = %{version}

%description devel
Development headers and auxiliary files for developing with %{name}.

%prep
tar xpf %{SOURCE1}
%autosetup -p1 -n ntirpc-%{version}%{?dev:%{dev}}

%build
export VERBOSE=1
mv ../prometheus-cpp-lite-%{prometh_ver_long}/* ./src/monitoring/prometheus-cpp-lite
%cmake \
    -DOVERRIDE_INSTALL_PREFIX=/usr \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DCMAKE_COLOR_MAKEFILE:BOOL=OFF \
    -DTIRPC_EPOLL=1 \
    -DUSE_GSS=ON \
    -DUSE_TLS=ON \
    -DUSE_RPC_RDMA=ON \
%ifarch x86_64 aarch64
    -DCMAKE_LINKER=%{_bindir}/ld.mold \
%endif
    "-GUnix Makefiles"

export GCC_COLORS=
%cmake_build

%install
## make install is broken in various ways
## make install DESTDIR=%%{buildroot}
mkdir -p %{buildroot}%{_libdir}/pkgconfig

%cmake_install
install -p -m 644 src/monitoring/include/monitoring.h %{buildroot}%{_includedir}/ntirpc
mv src/monitoring/prometheus-cpp-lite/core/include/prometheus %{buildroot}%{_includedir}/ntirpc
ln -s %{name}.so.%{version} %{buildroot}%{_libdir}/%{name}.so.16
ln -s %{name}monitoring.so.%{version} %{buildroot}%{_libdir}/%{name}monitoring.so.16

%files
%{_libdir}/libntirpc.so.*
%{_libdir}/libntirpcmonitoring.so.*
%{!?_licensedir:%global license %%doc}
%license COPYING
%doc NEWS README

%files devel
%{_libdir}/libntirpc.so
%{_libdir}/libntirpcmonitoring.so
%{_includedir}/ntirpc/
%{_libdir}/pkgconfig/libntirpc.pc

%changelog
* Mon Dec 21 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 16.0-1
- ntirpc-16.0 GA (side tag f46-build-side-154028)

* Wed Nov 25 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.11-1
- ntirpc-15.11 GA (side tag f46-build-side-161844)

* Fri Oct 2 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.7-1
- ntirpc-15.7 GA (side tag f46-build-side-154028)

* Fri Sep 18 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.5-1
- ntirpc-15.5 GA (side tag f46-build-side-152202)

* Mon Sep 14 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.3-2
- ntirpc-15.3 (side tag f46-build-side-151546)
- ntirpc-15.4ish, include monitoring fix accidently omitted

* Thu Sep 3 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.3-1
- ntirpc-15.3 GA (side tag f46-build-side-150285)

* Mon Aug 24 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.2-1
- ntirpc-15.2 GA (side tag f46-build-side-148584)

* Mon Aug 17 2026 Kaleb S. KEITHLEY <kkeithle at redhat.com> 15.0-1
- ntirpc-15.0 GA (side tag f46-build-side-147764)
