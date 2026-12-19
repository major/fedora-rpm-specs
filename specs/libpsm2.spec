# SPDX-License-Identifier: BSD-3-Clause OR GPL-2.0-only
# Copyright 2014-2020 Intel Corporation
# Copyright 2021-2026 Cornelis Networks
Summary: Cornelis PSM2 Libraries
Name: libpsm2
Version: 12.0.1
Release: %autorelease
License: BSD-3-Clause OR GPL-2.0-only
URL: https://github.com/cornelisnetworks/opa-psm2/

Source0: https://github.com/cornelisnetworks/opa-psm2/archive/refs/tags/PSM2_%{version}.tar.gz

# The Omni-Path product is supported on x86_64 only:
ExclusiveArch: x86_64
# kmod ships kmod.pc since v32 (March 2024). EL10 has it backported into its
# kmod 31, EL9's kmod 31 does not have it.
%if 0%{?fedora} || 0%{?rhel} >= 10
%global has_kmod_pc 1
%endif
BuildRequires: libuuid-devel
BuildRequires: numactl-devel
BuildRequires: systemd
BuildRequires: gcc
BuildRequires: make
%{?has_kmod_pc:BuildRequires: pkgconfig(kmod)}
BuildRequires: pkgconfig(udev)
Obsoletes: hfi1-psm < 1.0.0

%package devel
Summary: Development files for Intel PSM
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: libuuid-devel

%package compat
Summary: Compat library for Cornelis PSM2
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: systemd-udev

%global _privatelibs libpsm_infinipath[.]so[.]1.*
%global __provides_exclude ^(%{_privatelibs})$
%global __requires_exclude ^(%{_privatelibs})$

%description
The PSM2 messaging API is a low-level user-level communications interface for
the Cornelis Omni-Path family of products.
PSM2 users are enabled with mechanisms necessary to implement higher level
communications interfaces in parallel environments.

%description devel
Development files for the Cornelis PSM2 library

%description compat
Support for MPIs linked with PSM versions < 2

%patchlist
# upstream commits PSM2_12.0.1..master
0001-Fix-strlcat-multiple-definition-build-error.patch
0002-Fix-unaligned-heap-allocations-of-aligned-structs.patch
0003-Fix-missing-memset-zero-caused-by-unaligned-heap-all.patch
0004-Update-copyright-URL-branding-in-libpsm2-specfile.patch
# Fix annocheck failure:
# Hardened: ./usr/lib64/libpsm2.so.2.2: FAIL: cf-protection test because no .note.gnu.property section = no control flow information
# Upstream pull request: https://github.com/cornelisnetworks/opa-psm2/pull/75
9000-Apply-CFLAGS-to-assembly-file-compilation.patch
# Cleanups from https://github.com/cornelisnetworks/opa-psm2/pull/76
9001-Makefile-Remove-unused-substitutions-from-specfile-t.patch
9002-Remove-obsolete-40-psm.rules-and-redundant-MODE-from.patch
9003-libpsm2.spec.in-drop-special-RHEL-6-handling.patch
9004-Makefile-detect-kmod-distconfdir-via-pkg-config.patch
9005-Makefile-fix-cuda-suffix-addition.patch
9006-Makefile-replace-DISTRO-detection-with-direct-Fedora.patch

%prep
%autosetup -p1 -n opa-psm2-PSM2_%{version}

%build
%{set_build_flags}
%{make_build} WERROR=

%install
%make_install %{!?has_kmod_pc:LIBPSM2_COMPAT_CONF_DIR=%{_prefix}/lib}
rm -f %{buildroot}%{_libdir}/*.a

%ldconfig_scriptlets

%files
%license COPYING
%{_libdir}/libpsm2.so.2.*
%{_libdir}/libpsm2.so.2

%files devel
%{_libdir}/libpsm2.so
%{_includedir}/psm2.h
%{_includedir}/psm2_mq.h
%{_includedir}/psm2_am.h
%{_includedir}/hfi1diag

%files compat
%{_libdir}/psm2-compat
%{_udevrulesdir}/40-psm-compat.rules
%{_prefix}/lib/libpsm2
%{_prefix}/lib/modprobe.d/libpsm2-compat.conf

%changelog
%autochangelog
