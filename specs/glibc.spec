%global glibcsrcdir glibc-2.44.9000-548-g561f5d80ac
%global glibcversion 2.44.9000
# Pre-release tarballs are pulled in from git using a command that is
# effectively:
#
# git archive HEAD --format=tar --prefix=$(git describe --match 'glibc-*')/ \
#	> $(git describe --match 'glibc-*').tar
# gzip -9 $(git describe --match 'glibc-*').tar
#
# glibc_release_url is only defined when we have a release tarball.
# Conversly, glibc_autorequires is set for development snapshots, where
# dependencies based on symbol versions are inaccurate.
%{lua: if string.match(rpm.expand("%glibcsrcdir"), "^glibc%-[0-9.]+$") then
    rpm.define("glibc_release_url https://ftp.gnu.org/gnu/glibc/")
  end
  local major, minor = string.match(rpm.expand("%glibcversion"),
                                    "^([0-9]+)%.([0-9]+)%.9000$")
  if major and minor then
    rpm.define("glibc_autorequires 1")
    -- The minor version in a .9000 development version lags the actual
    -- symbol version by one.
    local symver = "GLIBC_" .. major .. "." .. (minor + 1)
    rpm.define("glibc_autorequires_symver " .. symver)
  else
    rpm.define("glibc_autorequires 0")
  end}
##############################################################################
# We support the following options:
# --with/--without,
# * testsuite - Running the testsuite.
# * benchtests - Running and building benchmark subpackage.
# * bootstrap - Bootstrapping the package.
# * werror - Build with -Werror
# * docs - Build with documentation and the required dependencies.
# * valgrind - Run smoke tests with valgrind to verify dynamic loader.
#
# You must always run the testsuite for production builds.
# Default: Always run the testsuite.
%bcond_without testsuite
# Default: Always build the benchtests.
%bcond_without benchtests
# Default: Not bootstrapping.
%bcond_with bootstrap
# Default: Enable using -Werror
%bcond_without werror
# Default: Always build documentation.
%bcond_without docs

# Default: Always run valgrind tests if there is architecture support.
%ifarch %{valgrind_arches}
%bcond_without valgrind
%else
%bcond_with valgrind
%endif
# Restrict %%{valgrind_arches} further in case there are problems with
# the smoke test.
%if %{with valgrind}
%ifarch ppc64 ppc64p7
# The valgrind smoke test does not work on ppc64, ppc64p7 (bug 1273103).
%undefine with_valgrind
%endif
%endif

# Build the POWER10 multilib, except where the baseline is already POWER10
%define buildpower10 0
%ifarch ppc64le
%if ! (0%{?rhel} >= 11)
%define buildpower10 1
%endif
%endif

%if %{with bootstrap}
# Disable benchtests, -Werror, docs, and valgrind if we're bootstrapping
%undefine with_benchtests
%undefine with_werror
%undefine with_docs
%undefine with_valgrind
%endif

# We do our own build flags management.  In particular, see
# glibc_shell_* below.
%undefine _auto_set_build_flags

##############################################################################
# Utility functions for pre/post scripts.  Stick them at the beginning of
# any lua %pre, %post, %postun, etc. sections to have them expand into
# those scripts.  It only works in lua sections and not anywhere else.
%global glibc_post_funcs %{expand:
-- We use lua because there may be no shell that we can run during
-- glibc upgrade. We used to implement much of %%post as a C program,
-- but from an overall maintenance perspective the lua in the spec
-- file was simpler and safer given the operations required.
-- All lua code will be ignored by rpm-ostree; see:
-- https://github.com/projectatomic/rpm-ostree/pull/1869
-- If we add new lua actions to the %%post code we should coordinate
-- with rpm-ostree and ensure that their glibc install is functional.
-- We must not use rpm.execute because this is a RPM 4.15 features and
-- we must still support downstream bootstrap with RPM 4.14 and missing
-- containerized boostrap.

-- Open-code rpm.execute with error message handling.
function post_exec (msg, program, ...)
  if rpm.spawn ~= nil then
    local status = rpm.spawn ({program, ...})
    if status == nil then
      io.stdout:write (msg)
      assert (nil)
    end
  else
    local pid = posix.fork ()
    if pid == 0 then
      posix.exec (program, ...)
      io.stdout:write (msg)
      assert (nil)
    elseif pid > 0 then
      posix.wait (pid)
    end
  end
end

function call_ldconfig ()
  post_exec("Error: call to ldconfig failed.\\n",
	    "ldconfig")
end

function update_gconv_modules_cache ()
  local iconv_dir = "%{_libdir}/gconv"
  local iconv_cache = iconv_dir .. "/gconv-modules.cache"
  local iconv_modules = iconv_dir .. "/gconv-modules"
  if posix.utime(iconv_modules) == 0 then
    if posix.utime (iconv_cache) == 0 then
      post_exec ("Error: call to %{_prefix}/sbin/iconvconfig failed.\\n",
		 "%{_prefix}/sbin/iconvconfig",
		 "-o", iconv_cache,
		 "--nostdlib",
		 iconv_dir)
    else
      io.stdout:write ("Error: Missing " .. iconv_cache .. " file.\\n")
    end
  end
end}

##############################################################################
# %%package glibc - The GNU C Library (glibc) core package.
##############################################################################
Summary: The GNU libc libraries
Name: glibc
Version: %{glibcversion}

# We'll use baserelease here for two reasons:
# - It is known to rpmdev-bumpspec, so it will be properly handled for mass-
#   rebuilds
# - It allows using the Release number without the %%dist tag in the dependency
#   generator to make the generated requires interchangeable between Rawhide
#   and ELN (.elnYY < .fcXX).
%global baserelease 12
Release: %{baserelease}%{?dist}

# Licenses:
#
# High level license status of the glibc source tree:
#
# * In general, GPLv2+ is used by programs, LGPLv2+ is used for
#   libraries.
#
# * LGPLv2+ with exceptions is used for things that are linked directly
#   into dynamically linked programs and shared libraries (e.g. crt
#   files, lib*_nonshared.a).  Historically, this exception also applies
#   to parts of libio.
#
# * GPLv2+ with exceptions is used for parts of the Arm unwinder.
#
# * GFDL is used for the documentation.
#
# * GPLv3+ is used for scripts/move-if-change.
#
# * Autoconf-related files are licensed as GPL-3.0-or-later WITH
#   Autoconf-exception-generic-3.0.
#
# * Texinfo-related files are licensed as GPL-3.0-or-later WITH
#   Texinfo-exception.
#
# * UNICODE v3 is used for the Unicode data files.
#
# * Some other licenses are used in various places (BSD, Inner-Net,
#   ISC, Public Domain, etc.).
#
# Licenses that make an appearance in the source tree but are not used:
#
# * HSRL and FSFAP are only used in test cases, which currently do not
#   ship in binary RPMs, so they are not listed here.
#
# * GPLv3+ is used by manual/texinfo.tex, which we do not use and a test and
#   some scripts that we do not ship, and so it is not listed here.
#
# * LGPLv3+ is used by some Hurd code, which we do not build.
#
# * A copyleft license is used in posix/runtests.c, but it is only a test
#   case and so the license is not listed here.
#
# * A "PCRE License" is used by PCRE.tests, but it is only a test case and
#   so the license is not listed here.
#
# * BSL-1.0 is only used by a test from boost and so the license is not
#   listed here.
#
# * Unlicense is used in an OpenRISC 1000 file which we don't support.
#
# SPDX references:
# https://spdx.org/licenses
# https://docs.fedoraproject.org/en-US/legal/allowed-licenses
# https://gitlab.com/fedora/legal/fedora-license-data
#
# SPDX license string based on evaluation of glibc-2.39 sources by
# ScanCode toolkit (https://github.com/nexB/scancode-toolkit),
# and accounting for exceptions listed above:
License: LGPL-2.1-or-later AND SunPro AND LGPL-2.1-or-later WITH GCC-exception-2.0 AND BSD-3-Clause AND GPL-2.0-or-later AND LGPL-2.1-or-later WITH GNU-compiler-exception AND GPL-2.0-only AND ISC AND LicenseRef-Fedora-Public-Domain AND HPND AND CMU-Mach AND LGPL-2.0-or-later AND Unicode-3.0 AND GFDL-1.1-or-later AND GPL-1.0-or-later AND FSFUL AND MIT AND Inner-Net-2.0 AND X11 AND GPL-2.0-or-later WITH GCC-exception-2.0 AND GFDL-1.3-only AND GFDL-1.1-only AND GPL-3.0-or-later AND GPL-3.0-or-later WITH Autoconf-exception-generic-3.0 AND GPL-3.0-or-later WITH Texinfo-exception

URL: http://www.gnu.org/software/glibc/
Source0: %{?glibc_release_url}%{glibcsrcdir}.tar.xz
Source1: bench.mk
Source2: glibc-bench-compare
Source3: glibc.req.in
Source4: glibc.attr
Source10: wrap-find-debuginfo.sh
Source11: parse-SUPPORTED.py
# Include in the source RPM for reference.
Source12: ChangeLog.old

# Flaky tests that do not fail the build.  The noarch file is used on all
# architectures.
Source20: allowed-failures-noarch.txt
Source21: allowed-failures-aarch64.txt
Source22: allowed-failures-i386.txt
Source23: allowed-failures-ppc64le.txt
Source24: allowed-failures-riscv64.txt
Source25: allowed-failures-s390x.txt
Source26: allowed-failures-x86_64.txt

# glibc_ldso: ABI-specific program interpreter name.  Used for debuginfo
# extraction (wrap-find-debuginfo.sh) and smoke testing ($run_ldso below).
#
# glibc_has_libnldbl: -lnldbl is supported for long double as double.
#
# glibc_has_libmvec: libmvec is available.
#
# glibc_has_libnsl: libnsl is available.
#
# glibc_has_libanl: libanl is available.
#
# glibc_has_libutil: libutil is available.
#
# glibc_rtld_early_cflags: The ABI baseline for architectures with
# potentially a later baseline.  The --with-rtld-early-cflags=
# configure option is passed to the main glibc build if this macro is
# defined.
%ifarch %{ix86}
%global glibc_ldso /lib/ld-linux.so.2
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%endif
%ifarch aarch64
%global glibc_ldso /lib/ld-linux-aarch64.so.1
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 1
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%endif
%ifarch loongarch64
%global glibc_ldso /lib64/ld-linux-loongarch-lp64d.so.1
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 0
%global glibc_has_libnsl 0
%global glibc_has_libanl 0
%global glibc_has_libutil 0
%endif
%ifarch ppc
%global glibc_ldso /lib/ld.so.1
%global glibc_has_libnldbl 1
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%endif
%ifarch ppc64
%global glibc_ldso /lib64/ld64.so.1
%global glibc_has_libnldbl 1
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%endif
%ifarch ppc64le
%global glibc_ldso /lib64/ld64.so.2
%global glibc_has_libnldbl 1
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%define glibc_rtld_early_cflags -mcpu=power8
%endif
%ifarch riscv64
%global glibc_ldso /lib/ld-linux-riscv64-lp64d.so.1
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%define glibc_rtld_early_cflags -march=rv64gc
%endif
%ifarch s390
%global glibc_ldso /lib/ld.so.1
%global glibc_has_libnldbl 1
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%define glibc_rtld_early_cflags -march=z13
%endif
%ifarch s390x
%global glibc_ldso /lib/ld64.so.1
%global glibc_has_libnldbl 1
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%define glibc_rtld_early_cflags -march=z13
%endif
%ifarch x86_64 x86_64_v2 x86_64_v3 x86_64_v4
%global glibc_ldso /lib64/ld-linux-x86-64.so.2
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 1
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%define glibc_rtld_early_cflags -march=x86-64
%endif

# This is necessary to enable source RPM building under noarch, as
# used by some build environments.
%ifarch noarch
%global glibc_ldso /lib/ld.so
%global glibc_has_libnldbl 0
%global glibc_has_libmvec 0
%global glibc_has_libnsl 1
%global glibc_has_libanl 1
%global glibc_has_libutil 1
%endif

######################################################################
# Activate the wrapper script for debuginfo generation, by rewriting
# the definition of __debug_install_post.
%{lua:
local wrapper = rpm.expand("%{SOURCE10}")
local sysroot = rpm.expand("%{glibc_sysroot}")
local original = rpm.expand("%{macrobody:__debug_install_post}")
-- Strip leading newline.  It confuses the macro redefinition.
-- Avoid embedded newlines that confuse the macro definition.
original = original:match("^%s*(.-)%s*$"):gsub("\\\n", "")
rpm.define("__debug_install_post bash " .. wrapper
  .. " " .. sysroot .. " %{_prefix}%{glibc_ldso} " .. original)
}

# sysroot package support.  These contain arch-specific packages, so
# turn off the rpmbuild check.
%global _binaries_in_noarch_packages_terminate_build 0
# Variant of %%dist that contains just the distribution release, no affixes.
%{?fedora:%global sysroot_dist fc%{fedora}}
%{?rhel:%global sysroot_dist el%{rhel}}
%{?!sysroot_dist:%global sysroot_dist root}
# The name of the sysroot package.
%global sysroot_package_arch sysroot-%{_arch}-%{sysroot_dist}-%{name}
# Installed path for the sysroot tree.  Must contain /sys-root/, which
# triggers filtering.
%global sysroot_prefix /usr/%{_arch}-redhat-linux/sys-root/%{sysroot_dist}

# The wrapper script relies on the fact that debugedit does not change
# build IDs.
%global _no_recompute_build_ids 1
%undefine _unique_build_ids

%ifarch %{ix86}
# The memory tracing tools (like mtrace, memusage) in glibc-utils only work
# when the corresponding memory tracing libraries are preloaded.  So we ship
# memory allocation tracing/checking libraries in glibc-utils, except on
# i686 where we need to ship them in glibc.i686.  This is because
# glibc-utils.x86_64 will contain only the 64-bit version of these
# libraries.
%global glibc_ship_tracelibs_in_utils 0
%else
%global glibc_ship_tracelibs_in_utils 1
%endif

##############################################################################
# Patches:
# - See each individual patch file for origin and upstream status.
# - For new patches follow template.patch format.
##############################################################################
Patch13: glibc-fedora-localedata-rh61908.patch
Patch17: glibc-cs-path.patch
Patch18: glibc-rh2426825.patch

##############################################################################
# Continued list of core "glibc" package information:
##############################################################################
Obsoletes: glibc-profile < 2.4
Obsoletes: nscd < 2.35
Provides: ldconfig
%if "%{_sbindir}" == "%{_bindir}"
# We rely on filesystem to create the compat symlinks for us
Requires: filesystem(unmerged-sbin-symlinks)
%endif
Provides: /sbin/ldconfig
Provides: /usr/sbin/ldconfig
# Historic file paths provided for backwards compatibility.
Provides: %{glibc_ldso}

# The dynamic linker supports DT_GNU_HASH
Provides: rtld(GNU_HASH)

# We need libgcc for cancellation support in POSIX threads.
Requires: libgcc%{_isa}

Requires: glibc-common = %{version}-%{release}

# Various components (regex, glob) have been imported from gnulib.
Provides: bundled(gnulib)

Requires(pre): filesystem
Requires: filesystem

%ifarch %{ix86}
# Automatically install the 32-bit variant if the 64-bit variant has
# been installed.  This covers the case when glibc.i686 is installed
# after nss_*.x86_64.  (See below for the other ordering.)
Recommends: (nss_db(x86-32) if nss_db(x86-64))
Recommends: (nss_hesiod(x86-32) if nss_hesiod(x86-64))
# Deinstall the glibc32 package if present.  This helps tests that do
# not run against the compose.
Conflicts: glibc32 <= %{version}-%{release}
Obsoletes: glibc32 <= %{version}-%{release}
%endif

# This is for building auxiliary programs like memusage
# For initial glibc bootstraps it can be commented out
%if %{without bootstrap}
BuildRequires: gd-devel libpng-devel zlib-devel
%endif
%if %{with docs}
%endif
%if %{without bootstrap}
BuildRequires: libselinux-devel >= 1.33.4-3
%endif
BuildRequires: audit-libs-devel >= 1.1.3, sed >= 3.95, libcap-devel, gettext
# We need procps-ng (/bin/ps), util-linux (/bin/kill), and gawk (/bin/awk),
# but it is more flexible to require the actual programs and let rpm infer
# the packages. However, until bug 1259054 is widely fixed we avoid the
# following:
# BuildRequires: /bin/ps, /bin/kill, /bin/awk
# And use instead (which should be reverted some time in the future):
BuildRequires: procps-ng, util-linux, gawk
BuildRequires: systemtap-sdt-devel

%if %{with valgrind}
# Require valgrind for smoke testing the dynamic loader to make sure we
# have not broken valgrind.
BuildRequires: valgrind
%endif

# We use python for the microbenchmarks and locale data regeneration
# from unicode sources (carried out manually). We choose python3
# explicitly because it supports both use cases.  On some
# distributions, python3 does not actually install /usr/bin/python3,
# so we also depend on python3-devel.
BuildRequires: python3 python3-devel

# This GCC version is needed for -fstack-clash-protection support.
BuildRequires: gcc >= 7.2.1-6
%global enablekernel 3.2
Conflicts: kernel < %{enablekernel}
%define target %{_target_cpu}-redhat-linux
%ifarch ppc64le
%global target ppc64le-redhat-linux
%endif

# GNU make 4.0 introduced the -O option.
BuildRequires: make >= 4.0

# The intl subsystem generates a parser using bison.
BuildRequires: bison >= 2.7

# binutils 2.30-17 is needed for --generate-missing-build-notes.
BuildRequires: binutils >= 2.30-17

# Earlier releases have broken support for IRELATIVE relocations
Conflicts: prelink < 0.4.2

%if %{without bootstrap}
%if %{with testsuite}
BuildRequires: diffutils
# The testsuite builds static C++ binaries that require a C++ compiler,
# static C++ runtime from libstdc++-static, and lastly static glibc.
BuildRequires: gcc-c++
BuildRequires: libstdc++-static
# A configure check tests for the ability to create static C++ binaries
# before glibc is built and therefore we need a glibc-static for that
# check to pass even if we aren't going to use any of those objects to
# build the tests.
BuildRequires: glibc-static

# libidn2 (but not libidn2-devel) is needed for testing AI_IDN/NI_IDN.
BuildRequires: libidn2

# The testsuite runs mtrace, which is a perl script
BuildRequires: perl-interpreter
%endif
%endif

# The compressed character maps and info files both require gzip for
# building.
#
# We support using gzip (gzip) or bzip (bzip2) at runtime to decompress
# the character maps, but we don't require them with Requires: to be
# able to use the 'locale' program with the installed compressed maps
# since this is a rare activity for most deployments.
BuildRequires: gzip

# Filter out all GLIBC_PRIVATE symbols since they are internal to
# the package and should not be examined by any other tool.
%global __filter_GLIBC_PRIVATE 1
%global __provides_exclude ^libc_malloc_debug\\.so.*$

# For language packs we have glibc require a virtual dependency
# "glibc-langpack" wich gives us at least one installed langpack.
# If no langpack providing 'glibc-langpack' was installed you'd
# get language-neutral support e.g. C, POSIX, and C.UTF-8 locales.
# In the past we used to install the glibc-all-langpacks by default
# but we no longer do this to minimize container and VM sizes.
# Today you must actively use the language packs infrastructure to
# install language support.
Requires: glibc-langpack = %{version}-%{release}
Suggests: glibc-minimal-langpack = %{version}-%{release}

# Suggest extra gconv modules so that they are installed by default but can be
# removed if needed to build a minimal OS image.
Recommends: glibc-gconv-extra%{_isa} = %{version}-%{release}
# Use redhat-rpm-config as a marker for a buildroot configuration, and
# unconditionally pull in glibc-gconv-extra in that case.
Requires: (glibc-gconv-extra%{_isa} = %{version}-%{release} if redhat-rpm-config)

%description
The glibc package contains standard libraries which are used by
multiple programs on the system. In order to save disk space and
memory, as well as to make upgrading easier, common system code is
kept in one place and shared between programs. This particular package
contains the most important sets of shared libraries: the standard C
library and the standard math library. Without these two libraries, a
Linux system will not function.

%if %{glibc_has_libnsl}
######################################################################
# libnsl subpackage
######################################################################

%package -n libnsl
Summary: Legacy support library for NIS
Requires: %{name}%{_isa} = %{version}-%{release}

%description -n libnsl
This package provides the legacy version of libnsl library, for
accessing NIS services.

This library is provided for backwards compatibility only;
applications should use libnsl2 instead to gain IPv6 support.

%endif
##############################################################################
# glibc "devel" sub-package
##############################################################################
%package devel
Summary: Object files for development using standard C libraries.
Requires: %{name} = %{version}-%{release}
Requires: libxcrypt-devel%{_isa} >= 4.0.0
Requires: kernel-headers >= 3.2
BuildRequires: kernel-headers >= 3.2
# For backwards compatibility, when the glibc-headers package existed.
Provides: glibc-headers = %{version}-%{release}
Provides: glibc-headers(%{_target_cpu})
Obsoletes: glibc-headers < %{version}-%{release}
# For backwards compatibility with alternative Fedora approach to
# work around multilib issue in composes.
%if 0%{?fedora}
%ifarch x86_64
Provides: glibc-headers-x86 = %{version}-%{release}
Obsoletes: glibc-headers-x86 < %{version}-%{release}
%endif
%ifarch s390x
Provides: glibc-headers-s390 = %{version}-%{release}
Obsoletes: glibc-headers-s390 < %{version}-%{release}
%endif
%endif

%description devel
The glibc-devel package contains the object files necessary
for developing programs which use the standard C libraries (which are
used by nearly all programs).  If you are developing programs which
will use the standard C libraries, your system needs to have these
standard object files available in order to create the
executables.

Install glibc-devel if you are going to develop programs which will
use the standard C libraries.

##############################################################################
# glibc "doc" sub-package
##############################################################################
%if %{with docs}
%package doc
Summary: Documentation for GNU libc
BuildArch: noarch
Requires: %{name} = %{version}-%{release}

# Removing texinfo will cause check-safety.sh test to fail because it seems to
# trigger documentation generation based on dependencies.  We need to fix this
# upstream in some way that doesn't depend on generating docs to validate the
# texinfo.  I expect it's simply the wrong dependency for that target.
BuildRequires: texinfo >= 5.0

%description doc
The glibc-doc package contains The GNU C Library Reference Manual in info
format.  Additional package documentation is also provided.
%endif

##############################################################################
# glibc "static" sub-package
##############################################################################
%package static
Summary: C library static libraries for -static linking.
Requires: %{name}-devel = %{version}-%{release}
Requires: libxcrypt-static%{?_isa} >= 4.0.0

%description static
The glibc-static package contains the C library static libraries
for -static linking.  You don't need these, unless you link statically,
which is highly discouraged.

##############################################################################
# glibc "common" sub-package
##############################################################################
%package common
Summary: Common binaries and locale data for glibc
Requires: %{name} = %{version}-%{release}
Recommends: tzdata >= 2003a

%if "%{_sbindir}" == "%{_bindir}"
# We rely on filesystem to create the compat symlinks for us
Requires: filesystem(unmerged-sbin-symlinks)
%endif

%description common
The glibc-common package includes common binaries for the GNU libc
libraries, as well as national language (locale) support.

######################################################################
# File triggers to do ldconfig calls automatically (see rhbz#1380878)
######################################################################

# File triggers for when libraries are added or removed in standard
# paths.
%transfiletriggerin common -P 2000000 -p <lua> -- /lib /usr/lib /lib64 /usr/lib64
%glibc_post_funcs
call_ldconfig()
%end

%transfiletriggerpostun common -P 2000000 -p <lua> -- /lib /usr/lib /lib64 /usr/lib64
%glibc_post_funcs
call_ldconfig()
%end

# We need to run ldconfig manually because __brp_ldconfig assumes that
# glibc itself is always installed in $RPM_BUILD_ROOT, but with sysroots
# we may be installed into a subdirectory of that path.  Therefore we
# unset __brp_ldconfig and run ldconfig by hand with the sysroots path
# passed to -r.
%undefine __brp_ldconfig

######################################################################

%package locale-source
Summary: The sources for the locales
Requires: %{name} = %{version}-%{release}
Requires: %{name}-common = %{version}-%{release}

# This subpackage contains gzip compressed charmaps
Requires: gzip

%description locale-source
The sources for all locales provided in the language packs.
If you are building custom locales you will most likely use
these sources as the basis for your new locale.

# We define a global regular expression to capture all of the locale
# sources. We use it later when constructing the various packages.
%global locale_rx eo syr tok *_*

%{lua:
-- To make lua-mode happy: '

-- List of supported locales.  This is used to generate the langpack
-- subpackages below.  This table needs adjustments if the set of
-- glibc locales changes.  "code" is the glibc code for the language
-- (before the "_".  "name" is the English translation of the language
-- name (for use in subpackage descriptions).  "regions" is a table of
-- variant specifiers (after the "_", excluding "@" and "."
-- variants/charset specifiers).  The table must be sorted by the code
-- field, and the regions table must be sorted as well.
--
-- English translations of language names can be obtained using (for
-- the "aa" language in this example):
--
-- python3 -c 'import langtable; print(langtable.language_name("aa", languageIdQuery="en"))'

local locales =  {
  { code="aa", name="Afar", regions={ "DJ", "ER", "ET" } },
  { code="af", name="Afrikaans", regions={ "ZA" } },
  { code="agr", name="Aguaruna", regions={ "PE" } },
  { code="ak", name="Akan", regions={ "GH" } },
  { code="am", name="Amharic", regions={ "ET" } },
  { code="an", name="Aragonese", regions={ "ES" } },
  { code="anp", name="Angika", regions={ "IN" } },
  {
    code="ar",
    name="Arabic",
    regions={
      "AE",
      "BH",
      "DZ",
      "EG",
      "IN",
      "IQ",
      "JO",
      "KW",
      "LB",
      "LY",
      "MA",
      "OM",
      "QA",
      "SA",
      "SD",
      "SS",
      "SY",
      "TN",
      "YE" 
    } 
  },
  { code="as", name="Assamese", regions={ "IN" } },
  { code="ast", name="Asturian", regions={ "ES" } },
  { code="ayc", name="Southern Aymara", regions={ "PE" } },
  { code="az", name="Azerbaijani", regions={ "AZ", "IR" } },
  { code="be", name="Belarusian", regions={ "BY" } },
  { code="bem", name="Bemba", regions={ "ZM" } },
  { code="bg", name="Bulgarian", regions={ "BG" } },
  { code="bhb", name="Bhili", regions={ "IN" } },
  { code="bho", name="Bhojpuri", regions={ "IN", "NP" } },
  { code="bi", name="Bislama", regions={ "VU" } },
  { code="bn", name="Bangla", regions={ "BD", "IN" } },
  { code="bo", name="Tibetan", regions={ "CN", "IN" } },
  { code="br", name="Breton", regions={ "FR" } },
  { code="brh", name="Brahui", regions={ "PK" } },
  { code="brx", name="Bodo", regions={ "IN" } },
  { code="bs", name="Bosnian", regions={ "BA" } },
  { code="bua", name="Buriat", regions={ "RU" } },
  { code="byn", name="Blin", regions={ "ER" } },
  { code="ca", name="Catalan", regions={ "AD", "ES", "FR", "IT" } },
  { code="ce", name="Chechen", regions={ "RU" } },
  { code="chr", name="Cherokee", regions={ "US" } },
  { code="ckb", name="Central Kurdish", regions={ "IQ" } },
  { code="cmn", name="Mandarin Chinese", regions={ "TW" } },
  { code="crh", name="Crimean Turkish", regions={ "RU", "UA" } },
  { code="cs", name="Czech", regions={ "CZ" } },
  { code="csb", name="Kashubian", regions={ "PL" } },
  { code="cv", name="Chuvash", regions={ "RU" } },
  { code="cy", name="Welsh", regions={ "GB" } },
  { code="da", name="Danish", regions={ "DK" } },
  {
    code="de",
    name="German",
    regions={ "AT", "BE", "CH", "DE", "IT", "LI", "LU" } 
  },
  { code="doi", name="Dogri", regions={ "IN" } },
  { code="dsb", name="Lower Sorbian", regions={ "DE" } },
  { code="dv", name="Divehi", regions={ "MV" } },
  { code="dz", name="Dzongkha", regions={ "BT" } },
  { code="el", name="Greek", regions={ "CY", "GR" } },
  {
    code="en",
    name="English",
    regions={
      "AG",
      "AU",
      "BD",
      "BW",
      "CA",
      "DK",
      "GB",
      "HK",
      "IE",
      "IL",
      "IN",
      "NG",
      "NZ",
      "PH",
      "SC",
      "SE",
      "SG",
      "US",
      "ZA",
      "ZM",
      "ZW"
    } 
  },
  { code="eo", name="Esperanto", regions={} },
  {
    code="es",
    name="Spanish",
    regions={
      "AR",
      "BO",
      "CL",
      "CO",
      "CR",
      "CU",
      "DO",
      "EC",
      "ES",
      "GT",
      "HN",
      "MX",
      "NI",
      "PA",
      "PE",
      "PR",
      "PY",
      "SV",
      "US",
      "UY",
      "VE" 
    } 
  },
  { code="et", name="Estonian", regions={ "EE" } },
  { code="eu", name="Basque", regions={ "ES" } },
  { code="fa", name="Persian", regions={ "IR" } },
  { code="ff", name="Fulah", regions={ "SN" } },
  { code="fi", name="Finnish", regions={ "FI" } },
  { code="fil", name="Filipino", regions={ "PH" } },
  { code="fo", name="Faroese", regions={ "FO" } },
  { code="fr", name="French", regions={ "BE", "CA", "CH", "FR", "LU" } },
  { code="fur", name="Friulian", regions={ "IT" } },
  { code="fy", name="Western Frisian", regions={ "DE", "NL" } },
  { code="ga", name="Irish", regions={ "IE" } },
  { code="gbm", name="Garhwali", regions={ "IN" } },
  { code="gd", name="Scottish Gaelic", regions={ "GB" } },
  { code="gez", name="Geez", regions={ "ER", "ET" } },
  { code="gl", name="Galician", regions={ "ES" } },
  { code="gu", name="Gujarati", regions={ "IN" } },
  { code="gv", name="Manx", regions={ "GB" } },
  { code="ha", name="Hausa", regions={ "NG" } },
  { code="hak", name="Hakka Chinese", regions={ "TW" } },
  { code="he", name="Hebrew", regions={ "IL" } },
  { code="hi", name="Hindi", regions={ "IN" } },
  { code="hif", name="Fiji Hindi", regions={ "FJ" } },
  { code="hne", name="Chhattisgarhi", regions={ "IN" } },
  { code="hr", name="Croatian", regions={ "HR" } },
  { code="hrx", name="Hunsrickisch", regions={ "BR" } },
  { code="hsb", name="Upper Sorbian", regions={ "DE" } },
  { code="ht", name="Haitian Creole", regions={ "HT" } },
  { code="hu", name="Hungarian", regions={ "HU" } },
  { code="hy", name="Armenian", regions={ "AM" } },
  { code="ia", name="Interlingua", regions={ "FR" } },
  { code="id", name="Indonesian", regions={ "ID" } },
  { code="ig", name="Igbo", regions={ "NG" } },
  { code="ik", name="Inupiaq", regions={ "CA" } },
  { code="is", name="Icelandic", regions={ "IS" } },
  { code="it", name="Italian", regions={ "CH", "IT" } },
  { code="iu", name="Inuktitut", regions={ "CA" } },
  { code="ja", name="Japanese", regions={ "JP" } },
  { code="ka", name="Georgian", regions={ "GE" } },
  { code="kab", name="Kabyle", regions={ "DZ" } },
  { code="kk", name="Kazakh", regions={ "KZ" } },
  { code="kl", name="Kalaallisut", regions={ "GL" } },
  { code="km", name="Khmer", regions={ "KH" } },
  { code="kn", name="Kannada", regions={ "IN" } },
  { code="ko", name="Korean", regions={ "KR" } },
  { code="kok", name="Konkani", regions={ "IN" } },
  { code="ks", name="Kashmiri", regions={ "IN" } },
  { code="ku", name="Kurdish", regions={ "TR" } },
  { code="kv", name="Komi", regions={ "RU" } },
  { code="kw", name="Cornish", regions={ "GB" } },
  { code="ky", name="Kyrgyz", regions={ "KG" } },
  { code="lb", name="Luxembourgish", regions={ "LU" } },
  { code="lg", name="Ganda", regions={ "UG" } },
  { code="li", name="Limburgish", regions={ "BE", "NL" } },
  { code="lij", name="Ligurian", regions={ "IT" } },
  { code="ln", name="Lingala", regions={ "CD" } },
  { code="lo", name="Lao", regions={ "LA" } },
  { code="lt", name="Lithuanian", regions={ "LT" } },
  { code="ltg", name="Latgalian", regions={ "LV" } },
  { code="lv", name="Latvian", regions={ "LV" } },
  { code="lzh", name="Literary Chinese", regions={ "TW" } },
  { code="mag", name="Magahi", regions={ "IN" } },
  { code="mai", name="Maithili", regions={ "IN", "NP" } },
  { code="mdf", name="Moksha", regions={ "RU" } },
  { code="mfe", name="Morisyen", regions={ "MU" } },
  { code="mg", name="Malagasy", regions={ "MG" } },
  { code="mhr", name="Meadow Mari", regions={ "RU" } },
  { code="mi", name="Maori", regions={ "NZ" } },
  { code="miq", name="Miskito", regions={ "NI" } },
  { code="mjw", name="Karbi", regions={ "IN" } },
  { code="mk", name="Macedonian", regions={ "MK" } },
  { code="ml", name="Malayalam", regions={ "IN" } },
  { code="mn", name="Mongolian", regions={ "MN" } },
  { code="mni", name="Manipuri", regions={ "IN" } },
  { code="mnw", name="Mon", regions={ "MM" } },
  { code="mr", name="Marathi", regions={ "IN" } },
  { code="ms", name="Malay", regions={ "MY" } },
  { code="mt", name="Maltese", regions={ "MT" } },
  { code="my", name="Burmese", regions={ "MM" } },
  { code="nan", name="Min Nan Chinese", regions={ "TW" } },
  { code="nb", name="Norwegian Bokmål", regions={ "NO" } },
  { code="nds", name="Low German", regions={ "DE", "NL" } },
  { code="ne", name="Nepali", regions={ "NP" } },
  { code="nhn", name="Tlaxcala-Puebla Nahuatl", regions={ "MX" } },
  { code="niu", name="Niuean", regions={ "NU", "NZ" } },
  { code="nl", name="Dutch", regions={ "AW", "BE", "NL" } },
  { code="nn", name="Norwegian Nynorsk", regions={ "NO" } },
  { code="nr", name="South Ndebele", regions={ "ZA" } },
  { code="nso", name="Northern Sotho", regions={ "ZA" } },
  { code="oc", name="Occitan", regions={ "FR" } },
  { code="om", name="Oromo", regions={ "ET", "KE" } },
  { code="or", name="Odia", regions={ "IN" } },
  { code="os", name="Ossetic", regions={ "RU" } },
  { code="pa", name="Punjabi", regions={ "IN", "PK" } },
  { code="pap", name="Papiamento", regions={ "AW", "CW" } },
  { code="pl", name="Polish", regions={ "PL" } },
  { code="ps", name="Pashto", regions={ "AF" } },
  { code="pt", name="Portuguese", regions={ "BR", "PT" } },
  { code="quz", name="Cusco Quechua", regions={ "PE" } },
  { code="raj", name="Rajasthani", regions={ "IN" } },
  { code="rif", name="Tarifit", regions={ "MA" } },
  { code="ro", name="Romanian", regions={ "RO" } },
  { code="ru", name="Russian", regions={ "RU", "UA" } },
  { code="rw", name="Kinyarwanda", regions={ "RW" } },
  { code="sa", name="Sanskrit", regions={ "IN" } },
  { code="sah", name="Sakha", regions={ "RU" } },
  { code="sat", name="Santali", regions={ "IN" } },
  { code="sc", name="Sardinian", regions={ "IT" } },
  { code="scn", name="Sicilian", regions={ "IT" } },
  { code="sd", name="Sindhi", regions={ "IN" } },
  { code="se", name="Northern Sami", regions={ "NO" } },
  { code="sgs", name="Samogitian", regions={ "LT" } },
  { code="shn", name="Shan", regions={ "MM" } },
  { code="shs", name="Shuswap", regions={ "CA" } },
  { code="si", name="Sinhala", regions={ "LK" } },
  { code="sid", name="Sidamo", regions={ "ET" } },
  { code="sk", name="Slovak", regions={ "SK" } },
  { code="sl", name="Slovenian", regions={ "SI" } },
  { code="sm", name="Samoan", regions={ "WS" } },
  { code="so", name="Somali", regions={ "DJ", "ET", "KE", "SO" } },
  { code="sq", name="Albanian", regions={ "AL", "MK" } },
  { code="sr", name="Serbian", regions={ "ME", "RS" } },
  { code="ss", name="Swati", regions={ "ZA" } },
  { code="ssy", name="Saho", regions={ "ER" } },
  { code="st", name="Southern Sotho", regions={ "ZA" } },
  { code="su", name="Sudanese", regions={ "ID" } },
  { code="sv", name="Swedish", regions={ "FI", "SE" } },
  { code="sw", name="Swahili", regions={ "KE", "TZ" } },
  { code="syr", name="Syriac", regions={} },
  { code="szl", name="Silesian", regions={ "PL" } },
  { code="ta", name="Tamil", regions={ "IN", "LK" } },
  { code="tcy", name="Tulu", regions={ "IN" } },
  { code="te", name="Telugu", regions={ "IN" } },
  { code="tg", name="Tajik", regions={ "TJ" } },
  { code="th", name="Thai", regions={ "TH" } },
  { code="the", name="Chitwania Tharu", regions={ "NP" } },
  { code="ti", name="Tigrinya", regions={ "ER", "ET" } },
  { code="tig", name="Tigre", regions={ "ER" } },
  { code="tk", name="Turkmen", regions={ "TM" } },
  { code="tl", name="Tagalog", regions={ "PH" } },
  { code="tn", name="Tswana", regions={ "ZA" } },
  { code="to", name="Tongan", regions={ "TO" } },
  { code="tok", name="Toki Pona", regions={} },
  { code="tpi", name="Tok Pisin", regions={ "PG" } },
  { code="tr", name="Turkish", regions={ "CY", "TR" } },
  { code="ts", name="Tsonga", regions={ "ZA" } },
  { code="tt", name="Tatar", regions={ "RU" } },
  { code="ug", name="Uyghur", regions={ "CN" } },
  { code="uk", name="Ukrainian", regions={ "UA" } },
  { code="unm", name="Unami language", regions={ "US" } },
  { code="ur", name="Urdu", regions={ "IN", "PK" } },
  { code="uz", name="Uzbek", regions={ "UZ" } },
  { code="ve", name="Venda", regions={ "ZA" } },
  { code="vi", name="Vietnamese", regions={ "VN" } },
  { code="wa", name="Walloon", regions={ "BE" } },
  { code="wae", name="Walser", regions={ "CH" } },
  { code="wal", name="Wolaytta", regions={ "ET" } },
  { code="wo", name="Wolof", regions={ "SN" } },
  { code="xh", name="Xhosa", regions={ "ZA" } },
  { code="yi", name="Yiddish", regions={ "US" } },
  { code="yo", name="Yoruba", regions={ "NG" } },
  { code="yue", name="Cantonese", regions={ "HK" } },
  { code="yuw", name="Yau", regions={ "PG" } },
  { code="zgh", name="Tamazight", regions={ "MA" } },
  { code="zh", name="Mandarin Chinese", regions={ "CN", "HK", "SG", "TW" } },
  { code="zu", name="Zulu", regions={ "ZA" } } 
}

-- Prints a list of LANGUAGE "_" REGION pairs.  The output is expected
-- to be identical to parse-SUPPORTED.py.  Called from the %%prep section.
function print_locale_pairs()
   for i = 1, #locales do
      local locale = locales[i]
      if #locale.regions == 0 then
	 print(locale.code .. "\n")
      else
	 for j = 1, #locale.regions do
	    print(locale.code .. "_" .. locale.regions[j] .. "\n")
	 end
      end
   end
end

local function compute_supplements(locale)
   local lang = locale.code
   local regions = locale.regions
   result = "langpacks-core-" .. lang
   for i = 1, #regions do
      result = result .. " or langpacks-core-" .. lang .. "_" .. regions[i]
   end
   return result
end

-- Emit the definition of a language pack package.
local function lang_package(locale)
   local lang = locale.code
   local langname = locale.name
   local suppl = compute_supplements(locale)
   print(rpm.expand([[

%package langpack-]]..lang..[[

Summary: Locale data for ]]..langname..[[

Provides: glibc-langpack = %{version}-%{release}
Requires: %{name} = %{version}-%{release}
Requires: %{name}-common = %{version}-%{release}
Supplements: ((glibc and (]]..suppl..[[)) unless glibc-all-langpacks)
%description langpack-]]..lang..[[

The glibc-langpack-]]..lang..[[ package includes the basic information required
to support the ]]..langname..[[ language in your applications.
%files -f langpack-]]..lang..[[.filelist langpack-]]..lang..[[
]]))
end

for i = 1, #locales do
   lang_package(locales[i])
end
}

# The glibc-all-langpacks provides the virtual glibc-langpack,
# and thus satisfies glibc's requirement for installed locales.
# Users can add one more other langauge packs and then eventually
# uninstall all-langpacks to save space.
%package all-langpacks
Summary: All language packs for %{name}.
Requires: %{name} = %{version}-%{release}
Requires: %{name}-common = %{version}-%{release}
Provides: %{name}-langpack = %{version}-%{release}
%description all-langpacks

# No %files, this is an empty package. The C/POSIX and
# C.UTF-8 files are already installed by glibc. We create
# minimal-langpack because the virtual provide of
# glibc-langpack needs at least one package installed
# to satisfy it. Given that no-locales installed is a valid
# use case we support it here with this package.
%package minimal-langpack
Summary: Minimal language packs for %{name}.
Provides: glibc-langpack = %{version}-%{release}
Requires: %{name} = %{version}-%{release}
Requires: %{name}-common = %{version}-%{release}
%description minimal-langpack
This is a Meta package that is used to install minimal language packs.
This package ensures you can use C, POSIX, or C.UTF-8 locales, but
nothing else. It is designed for assembling a minimal system.
%files minimal-langpack

# Infrequently used iconv converter modules.
%package gconv-extra
Summary: All iconv converter modules for %{name}.
Requires: %{name}%{_isa} = %{version}-%{release}
Requires: %{name}-common = %{version}-%{release}

%description gconv-extra
This package contains all iconv converter modules built in %{name}.

##############################################################################
# Subpackages for NSS modules except nss_files, nss_compat, nss_dns
##############################################################################

# This should remain it's own subpackage or "Provides: nss_db" to allow easy
# migration from old systems that previously had the old nss_db package
# installed. Note that this doesn't make the migration that smooth, the
# databases still need rebuilding because the formats were different.
# The nss_db package was deprecated in F16 and onwards:
# https://lists.fedoraproject.org/pipermail/devel/2011-July/153665.html
# The different database format does cause some issues for users:
# https://lists.fedoraproject.org/pipermail/devel/2011-December/160497.html
%package -n nss_db
Summary: Name Service Switch (NSS) module using hash-indexed files
Requires: %{name}%{_isa} = %{version}-%{release}
%ifarch x86_64
# Automatically install the 32-bit variant if the 64-bit variant has
# been installed.  This covers the case when glibc.i686 is installed
# before nss_db.x86_64.  (See above for the other ordering.)
Recommends: (nss_db(x86-32) if glibc(x86-32))
%endif

%description -n nss_db
The nss_db Name Service Switch module uses hash-indexed files in /var/db
to speed up user, group, service, host name, and other NSS-based lookups.

%package -n nss_hesiod
Summary: Name Service Switch (NSS) module using Hesiod
Requires: %{name}%{_isa} = %{version}-%{release}
%ifarch x86_64
# Automatically install the 32-bit variant if the 64-bit variant has
# been installed.  This covers the case when glibc.i686 is installed
# before nss_hesiod.x86_64.  (See above for the other ordering.)
Recommends: (nss_hesiod(x86-32) if glibc(x86-32))
%endif

%description -n nss_hesiod
The nss_hesiod Name Service Switch module uses the Domain Name System
(DNS) as a source for user, group, and service information, following
the Hesiod convention of Project Athena.

%package nss-devel
Summary: Development files for directly linking NSS service modules
Requires: %{name}%{_isa} = %{version}-%{release}
Requires: nss_db%{_isa} = %{version}-%{release}
Requires: nss_hesiod%{_isa} = %{version}-%{release}

%description nss-devel
The glibc-nss-devel package contains the object files necessary to
compile applications and libraries which directly link against NSS
modules supplied by glibc.

This is a rare and special use case; regular development has to use
the glibc-devel package instead.

##############################################################################
# glibc "utils" sub-package
##############################################################################
%package utils
Summary: Development utilities from GNU C library
Requires: %{name} = %{version}-%{release}

%description utils
The glibc-utils package contains memusage, a memory usage profiler,
mtrace, a memory leak tracer and xtrace, a function call tracer
which can be helpful during program debugging.

If unsure if you need this, don't install this package.

%if %{with benchtests}
%package benchtests
Summary: Benchmarking binaries and scripts for %{name}
%description benchtests
This package provides built benchmark binaries and scripts to run
microbenchmark tests on the system.
%endif

##############################################################################
# compat-libpthread-nonshared
# See: https://sourceware.org/bugzilla/show_bug.cgi?id=23500
##############################################################################
%package -n compat-libpthread-nonshared
Summary: Compatibility support for linking against libpthread_nonshared.a.

%description -n compat-libpthread-nonshared
This package provides compatibility support for applications that expect
libpthread_nonshared.a to exist. The support provided is in the form of
an empty libpthread_nonshared.a that allows dynamic links to succeed.
Such applications should be adjusted to avoid linking against
libpthread_nonshared.a which is no longer used. The static library
libpthread_nonshared.a is an internal implementation detail of the C
runtime and should not be expected to exist.

%if %{without bootstrap}
%package -n %sysroot_package_arch
Summary: Sysroot package for glibc, %{_arch} architecture
BuildArch: noarch
Provides: sysroot-%{_arch}-%{name}
# The files are not usable for execution, so do not provide nor
# require anything.
AutoReqProv: no

%description -n %sysroot_package_arch
This package contains development files for the glibc package
that can be installed across architectures.
%dnl %%{without bootstrap}
%endif

##############################################################################
# glibc32 (only for use in building GCC, not shipped)
##############################################################################
%ifarch x86_64
%package -n glibc32
Summary: The GNU libc libraries (32-bit)
Conflicts: glibc(x86-32)
%dnl The gcc package does not use ELF dependencies to install glibc32:
%dnl BuildRequires: (glibc32 or glibc-devel(%{__isa_name}-32))
%dnl Not generating the ELF dependencies for glibc32 makes it less likely
%dnl that the package is selected by accident over glibc.i686.
AutoReqProv: no

%description -n glibc32
This package is only used for internal building of multilib aware
packages, like gcc, due to a technical limitation in the distribution
build environment. Any package which needs both 32-bit and 64-bit
runtimes at the same time must install glibc32 (marked as a 64-bit
package) to access the 32-bit development files during a 64-bit build.

This package is not supported or intended for use outside of the
distribution build enviroment. Regular users can install both 32-bit and
64-bit runtimes and development files without any problems.

%endif

##############################################################################
# Prepare for the build.
##############################################################################
%prep
%autosetup -n %{glibcsrcdir} -p1

##############################################################################
# %%prep - Additional prep required...
##############################################################################
# Make benchmark scripts executable
chmod +x benchtests/scripts/*.py scripts/pylint

# Remove all files generated from patching.
find . -type f -size 0 -o -name "*.orig" -exec rm -f {} \;

# Ensure timestamps on configure files are current to prevent
# regenerating them.
touch `find . -name configure`

# Ensure *-kw.h files are current to prevent regenerating them.
touch locale/programs/*-kw.h

# Verify that our locales table is compatible with the locales table
# in the spec file.
set +x
echo '%{lua: print_locale_pairs()}' > localedata/SUPPORTED.spec
set -x
python3 %{SOURCE11} localedata/SUPPORTED > localedata/SUPPORTED.glibc
diff -u \
  --label "spec file" localedata/SUPPORTED.spec \
  --label "glibc localedata/SUPPORTED" localedata/SUPPORTED.glibc
rm localedata/SUPPORTED.spec localedata/SUPPORTED.glibc

##############################################################################
# Build glibc...
##############################################################################
%build
# Log osystem information
uname -a
LD_SHOW_AUXV=1 /bin/true
ld.so --list-diagnostics || true
ld.so --list-tunables || true
cat /proc/cpuinfo
cat /proc/sysinfo 2>/dev/null || true
cat /proc/meminfo
df

# Propgate select compiler flags from redhat-rpm-config.  These flags
# are target-dependent, so we use only those which are specified in
# redhat-rpm-config.  We keep the -m32/-m32/-m64 flags to support
# multilib builds.

%{lua:
-- Split the string argument into keys of an associate array.
-- The values are set to true.
local function string_to_array(s)
    local result = {}
    for e in string.gmatch(s, "%S+") do
        result[e] = true
    end
    return result
end

local inherit_flags = {}

-- These flags are put into the CC and CXX arguments to configure.
-- Alternate builds do not use the flags listed here, only the main build does.
inherit_flags.cc_main = string_to_array [[
-march=armv8-a+lse
-march=armv8.1-a
-march=haswell
-march=i686
-march=rva23u64
-march=x86-64
-march=x86-64-v2
-march=x86-64-v3
-march=x86-64-v4
-march=z13
-march=z14
-march=z15
-march=zEC12
-mcpu=power10
-mcpu=power8
-mcpu=power9
-mtune=generic
-mtune=power11
-mtune=power10
-mtune=power8
-mtune=power9
-mtune=z13
-mtune=z14
-mtune=z15
-mtune=z16
-mtune=z17
-mtune=zEC12
]]

-- Like inherit_flags_cc_main, but also used for alternate builds.
inherit_flags.cc = string_to_array [[
-m31
-m32
-m64
]]

-- These flags are passed through CFLAGS and CXXFLAGS.
inherit_flags.cflags = string_to_array [[
-O2
-O3
-Wall
-Wp,-D_GLIBCXX_ASSERTIONS
-fasynchronous-unwind-tables
-fno-omit-frame-pointer
-fstack-clash-protection
-funwind-tables
-g
-mbackchain
-mbranch-protection=standard
-mfpmath=sse
-mno-omit-leaf-frame-pointer
-msse2
-mstackrealign
-specs=/usr/lib/rpm/redhat/redhat-annobin-cc1
]]

-- Iterate over the build_cflags RPM variable and emit a shell
-- variable that contains the inherited flags of the indicated variant.
local function shell_build_flags(variant)
    local result = {}
    local inherit = assert(inherit_flags[variant])
    for f in string.gmatch(rpm.expand("%build_cflags"), "%S+") do
        if inherit[f] then
	    result[#result + 1] = f
	end
    end
    print("glibc_flags_" .. variant .. "=\"" .. table.concat(result, " ")
          .. "\"\n")
end

shell_build_flags('cc_main') -- Set $glibc_flags_cc_main.
shell_build_flags('cc') -- Set $glibc_flags_cc.
shell_build_flags('cflags') -- Set $glibc_flags_cflags.
}

%if 0%{?_annotated_build} > 0
# libc_nonshared.a cannot be built with the default hardening flags
# because the glibc build system is incompatible with
# -D_FORTIFY_SOURCE.  The object files need to be marked as to be
# skipped in annobin annotations.  (The -specs= variant of activating
# annobin does not work here because of flag ordering issues.)
# See <https://bugzilla.redhat.com/show_bug.cgi?id=1668822>.
BuildFlagsNonshared="-fplugin=annobin -fplugin-arg-annobin-disable -Wa,--generate-missing-build-notes=yes"
%endif

# Special flag to enable annobin annotations for statically linked
# assembler code.  Needs to be passed to make; not preserved by
# configure.
%global glibc_make_flags_as ASFLAGS="-g -Wa,--generate-missing-build-notes=yes"
%global glibc_make_flags %{glibc_make_flags_as}

##############################################################################
# %%build - Generic options.
##############################################################################
EnableKernel="--enable-kernel=%{enablekernel}"

##############################################################################
# build()
#	Build glibc in the directory $1, passing the rest of the arguments
#	as additional configure arguments.  Several
#	global values are used to determine build flags, kernel version,
#	system tap support, etc.
##############################################################################
build()
{
	local builddir=$1
	shift
	rm -rf $builddir
	mkdir $builddir
	pushd $builddir
	../configure "$@" \
		--prefix=%{_prefix} \
		--with-headers=%{_prefix}/include $EnableKernel \
		--with-nonshared-cflags="$BuildFlagsNonshared" \
		--enable-bind-now \
		--build=%{target} \
		--enable-stack-protector=strong \
		--enable-systemtap \
%ifarch %{ix86}
		--disable-multi-arch \
%endif
%if %{without werror}
		--disable-werror \
%endif
		--disable-profile \
%if %{with bootstrap}
		--without-selinux \
%endif
%ifarch aarch64
		--enable-memory-tagging \
%endif
		--disable-crypt \
	        --disable-build-nscd \
	        --disable-nscd \
		--enable-fortify-source \
		--disable-sframe \
		|| { cat config.log; false; }

	# We enable DT_GNU_HASH and DT_HASH for ld.so and DSOs to improve
	# compatibility with applications that expect DT_HASH e.g. Epic Games
	# Easy Anti-Cheat.  This is temporary as applications move to
	# supporting only DT_GNU_HASH.  This was initially enabled in Fedora
	# 37.  We also enable package notes via _package_note_flags for all
	# binaries (DSOs and programs).
	# We must use 'env' because it is the only way to pass, via the
	# environment, variables that set the initial Makefile values for
	# LDFLAGS used to build shared objects, the dynamic loader, and
	# auxiliary programs.
	env LDFLAGS.so="-Wl,--hash-style=both" \
		LDFLAGS-rtld="-Wl,--hash-style=both" \
		LDFLAGS="$LDFLAGS %{?_package_note_flags}" \
		%make_build -r %{glibc_make_flags}
	popd
}

%ifarch x86_64
# Build for the glibc32 package.
# There is no libatomic.so.1, so for robustness ensure it is not used.
build build-%{target}-32 \
  CC="gcc -m32 -fno-link-libatomic" \
  CXX="g++ -m32 -fno-link-libatomic" \
  CFLAGS="${glibc_flags_cflags/-m64/-m32}" \
  --host=i686-linux-gnu \
%dnl There is no libgcc_s.so.1, but building support/ requires it.
  --disable-libsupport \
#
%endif

# Default set of compiler options.
build build-%{target} \
  CC="gcc $glibc_flags_cc $glibc_flags_cc_main" \
  CXX="g++ $glibc_flags_cc $glibc_flags_cc_main" \
  CFLAGS="$glibc_flags_cflags" \
  %{?glibc_rtld_early_cflags:--with-rtld-early-cflags=%glibc_rtld_early_cflags} \
%ifarch x86_64
  --enable-cet \
%endif
#

# POWER10 build variant.
%if %{buildpower10}
build build-%{target}-power10 \
  CC="gcc $glibc_flags_cc" \
  CXX="g++ $glibc_flags_cc" \
  CFLAGS="$glibc_flags_cflags" \
  --with-cpu=power10 \
#
%endif


##############################################################################
# Install glibc...
##############################################################################
%install

# The built glibc is installed into a subdirectory of $RPM_BUILD_ROOT.
# For a system glibc that subdirectory is "/" (the root of the filesystem).
# This is called a sysroot (system root) and can be changed if we have a
# distribution that supports multiple installed glibc versions.
%global glibc_sysroot $RPM_BUILD_ROOT

# Create symbolic links for Features/UsrMove (aka UsrMerge, MoveToUsr).
# See below: Remove UsrMove symbolic links.
usrmove_file_names="bin lib lib64 sbin"
for d in $usrmove_file_names ; do
    mkdir -p "%{glibc_sysroot}/usr/$d"
    ln -s "usr/$d" "%{glibc_sysroot}/$d"
done

%ifarch x86_64
# Install for the glibc32 package.
pushd build-%{target}-32
%make_build install_root=%{glibc_sysroot} install
popd
pushd %{glibc_sysroot}
rm -rf etc var usr/bin usr/lib/gconv usr/libexec usr/sbin usr/share
rm -f lib/libnss_db* lib/libnss_hesiod* lib/libnsl* usr/lib/libnsl* usr/lib/libnss*
rm usr/lib/libc_malloc_debug.so
strip -g usr/lib/*.o
popd
mkdir glibc32-headers
cp -a %{glibc_sysroot}%{_includedir} glibc32-headers
%endif

# Build and install:
pushd build-%{target}
%make_build install_root=%{glibc_sysroot} install
%make_build install_root=%{glibc_sysroot} \
	install-locale-files -C ../localedata objdir=`pwd`
popd
# Locale creation via install-locale-files does not group identical files
# via hardlinks, so we must group them ourselves.
hardlink -c %{glibc_sysroot}/usr/lib/locale

%ifarch x86_64
# Verify that there are no unexpected differences in the header files common
# between i386 and x86_64.
diff -ur %{glibc_sysroot}%{_includedir} glibc32-headers/include \
     > glibc-32-64.diff || true
if test -s  glibc-32-64.diff ; then
    if test $(grep -v '^Only in ' glibc-32-64.diff | wc -l) -ne 0; then
	: Unexpected header file differences
	exit 1
    fi
else
    : Missing additional stubs header files.
fi
rm glibc-32-64.diff
rm -rf glibc32-headers
%endif

%if %{glibc_autorequires}
mkdir -p %{glibc_sysroot}/%{_rpmconfigdir} %{glibc_sysroot}/%{_fileattrsdir}
sed < %{SOURCE3} \
    -e s/@VERSION@/%{version}/ \
    -e s/@RELEASE@/%{baserelease}/ \
    -e s/@SYMVER@/%{glibc_autorequires_symver}/ \
    > %{glibc_sysroot}/%{_rpmconfigdir}/glibc.req
cp %{SOURCE4} %{glibc_sysroot}/%{_fileattrsdir}/glibc.attr
%endif

# Implement Changes/Unify_bin_and_sbin.
%if "%{_sbindir}" == "%{_bindir}"
mv %{glibc_sysroot}/usr/sbin/{iconvconfig,zic} %{glibc_sysroot}/%{_bindir}/
%endif

# install_different:
#	Install all core libraries into DESTDIR/SUBDIR. Either the file is
#	installed as a copy or a symlink to the default install (if it is the
#	same). The path SUBDIR_UP is the prefix used to go from
#	DESTDIR/SUBDIR to the default installed libraries e.g.
#	ln -s SUBDIR_UP/foo.so DESTDIR/SUBDIR/foo.so.
#	When you call this function it is expected that you are in the root
#	of the build directory, and that the default build directory is:
#	"../build-%{target}" (relatively).
#	The primary use of this function is to install alternate runtimes
#	into the build directory and avoid duplicating this code for each
#	runtime.
install_different()
{
	local lib libbase libbaseso dlib
	local destdir="$1"
	local subdir="$2"
	local subdir_up="$3"
	local libdestdir="$destdir/$subdir"
	# All three arguments must be non-zero paths.
	if ! [ "$destdir" \
	       -a "$subdir" \
	       -a "$subdir_up" ]; then
		echo "One of the arguments to install_different was emtpy."
		exit 1
	fi
	# Create the destination directory and the multilib directory.
	mkdir -p "$destdir"
	mkdir -p "$libdestdir"
	# Walk all of the libraries we installed...
	for lib in libc math/libm
	do
		libbase=${lib#*/}
		# Take care that `libbaseso' has a * that needs expanding so
		# take care with quoting.
		libbaseso=$(basename %{glibc_sysroot}/%{_libdir}/${libbase}.so.*)
		# Only install if different from default build library.
		if cmp -s ${lib}.so ../build-%{target}/${lib}.so; then
			ln -sf "$subdir_up"/$libbaseso $libdestdir/$libbaseso
		else
			cp -a ${lib}.so $libdestdir/$libbaseso
		fi
	done
}

%if %{buildpower10}
pushd build-%{target}-power10
install_different "$RPM_BUILD_ROOT/%{_libdir}/glibc-hwcaps" power10 ..
popd
%endif


##############################################################################
# Move files to the expected location
##############################################################################

# On riscv64 libraries end up installed into the lp64d/ subdirectory
# by default, but in Fedora that's a compatibility symlink (owned by
# the filesystem package) that we don't want to show up in paths.
# Let's move everything out.
%ifarch riscv64
mv %{glibc_sysroot}%{_libdir}/lp64d/* %{glibc_sysroot}/%{_libdir}/
rm -rf %{glibc_sysroot}%{_libdir}/lp64d/
%endif

##############################################################################
# Remove the files we don't want to distribute
##############################################################################

# Remove the libNoVersion files.
# XXX: This looks like a bug in glibc that accidentally installed these
#      wrong files. We probably don't need this today.
rm -f %{glibc_sysroot}/%{_libdir}/libNoVersion*

# Remove the old nss modules.
rm -f %{glibc_sysroot}%{_libdir}/libnss1-*
rm -f %{glibc_sysroot}%{_libdir}/libnss-*.so.1

# This statically linked binary is no longer necessary in a world where
# the default Fedora install uses an initramfs, and further we have rpm-ostree
# which captures the whole userspace FS tree.
# Further, see https://github.com/projectatomic/rpm-ostree/pull/1173#issuecomment-355014583
rm -f %{glibc_sysroot}/{usr/,}sbin/sln

##############################################################################
# Remove separate sbin directory
##############################################################################

# 'make install' insists on creating a separate /usr/sbin directory,
# Instead of fighting with this, just move things to the right location.
%if "%{_sbindir}" == "%{_bindir}"
mv "%{glibc_sysroot}/usr/sbin/"* "%{glibc_sysroot}/usr/bin/"
rmdir "%{glibc_sysroot}/usr/sbin"
%endif

######################################################################
# Run ldconfig to create all the symbolic links we need
######################################################################

# Note: This has to happen before creating /etc/ld.so.conf.

mkdir -p %{glibc_sysroot}/var/cache/ldconfig
truncate -s 0 %{glibc_sysroot}/var/cache/ldconfig/aux-cache

# ldconfig is statically linked, so we can use the new version.
%{glibc_sysroot}/%{_sbindir}/ldconfig -N -r %{glibc_sysroot}

##############################################################################
# Install info files
##############################################################################

%if %{with docs}
# Move the info files if glibc installed them into the wrong location.
if [ -d %{glibc_sysroot}%{_prefix}/info -a "%{_infodir}" != "%{_prefix}/info" ]; then
  mkdir -p %{glibc_sysroot}%{_infodir}
  mv -f %{glibc_sysroot}%{_prefix}/info/* %{glibc_sysroot}%{_infodir}
  rm -rf %{glibc_sysroot}%{_prefix}/info
fi

# Compress all of the info files.
gzip -9nvf %{glibc_sysroot}%{_infodir}/libc*

# Copy the debugger interface documentation over to the right location
mkdir -p %{glibc_sysroot}%{_docdir}/glibc
cp elf/rtld-debugger-interface.txt %{glibc_sysroot}%{_docdir}/glibc
cp posix/gai.conf %{glibc_sysroot}%{_docdir}/glibc
%else
rm -f %{glibc_sysroot}%{_infodir}/dir
rm -f %{glibc_sysroot}%{_infodir}/libc.info*
%endif

##############################################################################
# Create locale sub-package file lists
##############################################################################

olddir=`pwd`
pushd %{glibc_sysroot}%{_prefix}/lib/locale
rm -f locale-archive
$olddir/build-%{target}/elf/ld.so \
        --library-path $olddir/build-%{target}/ \
        $olddir/build-%{target}/locale/localedef \
	--alias-file=$olddir/intl/locale.alias \
        --prefix %{glibc_sysroot} --add-to-archive \
        %locale_rx
# Historically, glibc-all-langpacks deleted the file on updates (sic),
# so we need to restore it in the posttrans scriptlet (like the old
# glibc-all-langpacks versions)
ln locale-archive locale-archive.real

# Almost half the LC_CTYPE files in langpacks are identical to the C.utf8
# variant which is installed by default.  When we keep them as hardlinks,
# each langpack ends up retaining a copy.  If we convert these to symbolic
# links instead, we save ~350K each when they get installed that way.
#
# To simplify testing, do this for LC_NAME and LC_NUMERIC as well,
# although the savings are minimal.  (It is not clear what is smaller:
# multiple short symbolic links, or one file hard linked into multiple
# directories.)
pushd %{glibc_sysroot}/usr/lib/locale
for k in CTYPE NAME NUMERIC; do
  for f in $(find %locale_rx -samefile C.utf8/LC_$k); do
    rm $f && ln -s ../C.utf8/LC_$k $f
  done
done
popd

# Create the file lists for the language specific sub-packages:
for i in %locale_rx 
do
    lang=${i%%_*}
    if [ ! -e langpack-${lang}.filelist ]; then
        echo "%dir %{_prefix}/lib/locale" >> langpack-${lang}.filelist
    fi
    echo "%dir  %{_prefix}/lib/locale/$i" >> langpack-${lang}.filelist
    echo "%{_prefix}/lib/locale/$i/*" >> langpack-${lang}.filelist
done
popd
pushd %{glibc_sysroot}%{_prefix}/share/locale
for i in */LC_MESSAGES/libc.mo
do
    locale=${i%%%%/*}
    lang=${locale%%%%_*}
    echo "%lang($lang) %{_prefix}/share/locale/${i}" \
         >> %{glibc_sysroot}%{_prefix}/lib/locale/langpack-${lang}.filelist
done
popd
mv  %{glibc_sysroot}%{_prefix}/lib/locale/*.filelist .

##############################################################################
# Install configuration files for services
##############################################################################

# Include ld.so.conf
echo 'include ld.so.conf.d/*.conf' > %{glibc_sysroot}/etc/ld.so.conf
truncate -s 0 %{glibc_sysroot}/etc/ld.so.cache
chmod 644 %{glibc_sysroot}/etc/ld.so.conf
mkdir -p %{glibc_sysroot}/etc/ld.so.conf.d
truncate -s 0 %{glibc_sysroot}/etc/gai.conf

# Include %{_libdir}/gconv/gconv-modules.cache
truncate -s 0 %{glibc_sysroot}%{_libdir}/gconv/gconv-modules.cache
chmod 644 %{glibc_sysroot}%{_libdir}/gconv/gconv-modules.cache

# Remove any zoneinfo files; they are maintained by tzdata.
rm -rf %{glibc_sysroot}%{_prefix}/share/zoneinfo

# Make sure %config files have the same timestamp across multilib packages.
#
# XXX: Ideally ld.so.conf should have the timestamp of the spec file, but there
# doesn't seem to be any macro to give us that.  So we do the next best thing,
# which is to at least keep the timestamp consistent. The choice of using
# SOURCE0 is arbitrary.
touch -r %{SOURCE0} %{glibc_sysroot}/etc/ld.so.conf
touch -r inet/etc.rpc %{glibc_sysroot}/etc/rpc

%if %{with benchtests}
# Build benchmark binaries.  Ignore the output of the benchmark runs.
pushd build-%{target}
make BENCH_DURATION=1 bench-build
popd

# Copy over benchmark binaries.
mkdir -p %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests
cp $(find build-%{target}/benchtests -type f -executable) %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
# ... and the makefile.
for b in %{SOURCE1} %{SOURCE2}; do
	cp $b %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
done
# .. and finally, the comparison scripts.
cp benchtests/scripts/benchout.schema.json %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
cp benchtests/scripts/compare_bench.py %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
cp benchtests/scripts/import_bench.py %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
cp benchtests/scripts/validate_benchout.py %{glibc_sysroot}%{_prefix}/libexec/glibc-benchtests/
%endif

# The #line directives gperf generates do not give the proper
# file name relative to the build directory.
pushd locale
ln -sf programs/*.gperf .
popd
pushd iconv
ln -sf ../locale/programs/charmap-kw.gperf .
popd

%if %{with docs}
# Remove the `dir' info-heirarchy file which will be maintained
# by the system as it adds info files to the install.
rm -f %{glibc_sysroot}%{_infodir}/dir
%endif

# Disallow linking against libc_malloc_debug.
rm %{glibc_sysroot}%{_libdir}/libc_malloc_debug.so

# Strip all of the installed object files.
strip -g %{glibc_sysroot}%{_libdir}/*.o

# The xtrace and memusage scripts have hard-coded paths that need to be
# translated to a correct set of paths using the $LIB token which is
# dynamically translated by ld.so as the default lib directory.
for i in %{glibc_sysroot}%{_prefix}/bin/{xtrace,memusage}; do
%if %{with bootstrap}
  test -w $i || continue
%endif
  sed -e 's~=/%{_lib}/libpcprofile.so~=%{_libdir}/libpcprofile.so~' \
      -e 's~=/%{_lib}/libmemusage.so~=%{_libdir}/libmemusage.so~' \
      -e 's~='\''/\\\$LIB/libpcprofile.so~='\''%{_prefix}/\\$LIB/libpcprofile.so~' \
      -e 's~='\''/\\\$LIB/libmemusage.so~='\''%{_prefix}/\\$LIB/libmemusage.so~' \
      -i $i
done

##############################################################################
# Build an empty libpthread_nonshared.a for compatiliby with applications
# that have old linker scripts that reference this file. We ship this only
# in compat-libpthread-nonshared sub-package.
##############################################################################
ar cr %{glibc_sysroot}%{_libdir}/libpthread_nonshared.a

# Remove UsrMove symbolic links.
# These should not end in the packaged contents.
# They are part of the filesystem package.
for d in $usrmove_file_names ; do
    rm "%{glibc_sysroot}/$d"
done

###############################################################################
# Sysroot package creation.
###############################################################################

%if %{without bootstrap}
mkdir -p %{glibc_sysroot}/%{sysroot_prefix}
pushd %{glibc_sysroot}/%{sysroot_prefix}
mkdir -p usr/lib usr/lib64

cp -a %{glibc_sysroot}/%{_prefix}/include usr/.
%ifarch x86_64
# 32-bit headers for glibc32 don't go in the sysroot.
rm usr/include/gnu/*-32.h
%endif
for lib in lib lib64;  do
%ifarch x86_64
    if [ "$lib" = "lib" ]; then
	# 32-bit libraries built for glibc32 don't go in the sysroot.
	continue
    fi
%endif
    for pfx in "" %{_prefix}/; do
	if test -d %{glibc_sysroot}/$pfx$lib ; then
	    # Implement UsrMove: everything goes into usr/$lib.  Only
	    # copy files directly in $lib.
	    find %{glibc_sysroot}/$pfx$lib -maxdepth 1 -type f \
		| xargs -I '{}' cp  '{}' usr/$lib/.
	    # Symbolic links need to be adjusted for UsrMove: They
	    # need to stay within the same directory.
	    for sl in `find %{glibc_sysroot}/$pfx$lib -maxdepth 1 -type l`; do
		set +x
		slbase=$(basename $sl)
		sltarget=$(basename $(readlink $sl))
		if ! test -r usr/$lib/$sltarget; then
		    echo "$sl: inferred $sltarget ($(readlink $sl)) missing"
		    exit 1
		fi
		set -x
		ln -sf $sltarget usr/$lib/$slbase
	    done
	fi
    done
done

# Workaround for the lack of a kernel sysroot package.  Copy the
# kernel headers into the sysroot.
rpm -ql kernel-headers | grep "^/usr/include" | while read f ; do
    if test -f "$f" ; then
        install -D "$f" "./$f"
    fi
done

# Remove the executable bit from files in the sysroot.  This prevents
# debuginfo extraction.
find -type f | xargs chmod a-x

# Use sysroot-relative paths in linker script.  Ignore symbolic links.
sed -e 's,\([^0-9a-zA-Z=*]/lib\),/usr/lib,g' \
    -e 's,\([^0-9a-zA-Z=*]\)/,\1/,g' \
    -i $(find -type f -name 'lib[cm].so')

popd
%dnl %%{without bootstrap}
%endif

##############################################################################
# Beyond this point in the install process we no longer modify the set of
# installed files.
##############################################################################

# Placement of files in subpackages is mostly controlled by the
# %%files section below.  There are some exceptions where a subset of
# files are put in one package and need to be elided from another
# package, and it's not possible to do this easily using explicit file
# lists or directory matching.  For these exceptions. .filelist file
# are created.

# Make the sorting below more consistent.
export LC_ALL=C

# `make_sysroot_filelist PATH FIND-ARGS LIST` writes %%files section
# lines for files and directories in the sysroot under PATH to the
# file LIST, with FIND-ARGS passed to the find command.  The output is
# passed through sort.
make_sysroot_filelist () {
  (
    find "%{glibc_sysroot}$1" \( -type f -o -type l \) $2 \
      -printf "$1/%%P\n" || true
    find "%{glibc_sysroot}$1" -type d $2 -printf "%%%%dir $1/%%P\n" || true
  ) | sort > "$3"
}

# `remove_from_filelist FILE1 FILE2` removes the lines from FILE1
# which are also in FILE2.  The lines must not contain tabs, and the
# file is sorted as a side effect.  The input files must be sorted
# according to the sort command.
remove_from_filelist () {
    comm -23 "$1" "$2" > "$1.tmp"
    mv "$1.tmp" "$1"
}

# `split_sysroot_file_list DIR FIND-ARGS REGEXP MAIN-LIST EXCEPTIONS-LIST`
# creates a list of files in the sysroot subdirectory # DIR.
# Files and directories are enumerated with the find command,
# passing FIND-ARGS as an extra argument.  Those output paths that
# match REGEXP (an POSIX extended regular expression; all whitespace
# in it is removed before matching) are put into EXCEPTIONS-LIST.  The
# remaining files are put into MAIN-LIST.
split_sysroot_file_list () {
  make_sysroot_filelist "$1" "$2" "$4"
  grep -E -e "$(printf %%s "$3" | tr -d '[:space:]')" < "$4" > "$5"
  remove_from_filelist "$4" "$5"
}

# The primary gconv converters are in the glibc package, the rest goes
# into glibc-gconv-extra.  The Z9 and Z900 subpatterns are for
# s390x-specific converters.  The -name clause skips over files
# that are not loadable gconv modules.
split_sysroot_file_list \
  %{_libdir}/gconv '-name *.so' \
  'gconv/
   (CP1252
   |ISO8859-15?
   |UNICODE
   |UTF-[0-9]+
   |ISO-8859-1_CP037_Z900
   |UTF(8|16)_UTF(16|32)_Z9
   )\.so$' \
  gconv-extra.filelist glibc.filelist

##############################################################################
# Run the glibc testsuite
##############################################################################
%check
%if %{with testsuite}

# Run the glibc tests. If any tests fail to build we exit %check with
# an error, otherwise we print the test failure list and the failed
# test output and continue.  Write to standard error to avoid
# synchronization issues with make and shell tracing output if
# standard output and standard error are different pipes.
run_tests () {
  # Delay exiting from a test suite failure after reporting.
  local ret=0
  %make_build check || ret=$?
  set +x
  grep -v ^PASS: tests.sum > rpmbuild.tests.sum.not-passing || true
  # Only used FAILED TESTS if there were failures not on the allow-list.
  local label
  if test $ret -eq 0; then
      label=NON-PASSING
  else
      label=FAILED
  fi
  if test -n rpmbuild.tests.sum.not-passing ; then
    echo ===================$label TESTS===================== >&2
    echo "Target: $(basename "$(pwd)")" >& 2
    cat rpmbuild.tests.sum.not-passing >&2
    while read failed_code failed_test ; do
      for suffix in out test-result ; do
        if test -e "$failed_test.$suffix"; then
	  echo >&2
          echo "=====$failed_code $failed_test.$suffix=====" >&2
          cat -- "$failed_test.$suffix" >&2
	  echo >&2
        fi
      done
    done <rpmbuild.tests.sum.not-passing
  fi

  # Unconditonally dump differences in the system call list.
  echo "* System call consistency checks:" >&2
  cat misc/tst-syscall-list.out >&2
  set -x

  test $ret -eq 0 || exit $ret
}

# Increase timeouts
export TIMEOUTFACTOR=16
parent=$$
echo ====================TESTING=========================

# Install the allow-list into the source tree.  The
# architecture-specific file is optional (but all files should exist
# on the regular Fedora architectures).
cp %{_sourcedir}/allowed-failures-noarch.txt allowed-failures.txt
(cat %{_sourcedir}/allowed-failures-%{_arch}.txt || true) \
    >> allowed-failures.txt

# Default libraries.
pushd build-%{target}
run_tests
popd

%if %{buildpower10}
# Run this test only if the server supports Power10 instructions.
if LD_SHOW_AUXV=1 /bin/true | grep -E "AT_HWCAP2:[^$]*arch_3_1" > /dev/null; then
  echo ====================TESTING -mcpu=power10=============
  pushd build-%{target}-power10
  run_tests
  popd
fi
%endif

echo ====================TESTING END=====================
PLTCMD='/^Relocation section .*\(\.rela\?\.plt\|\.rela\.IA_64\.pltoff\)/,/^$/p'
echo ====================PLT RELOCS LD.SO================
readelf -Wr %{glibc_sysroot}%{_libdir}/ld-*.so | sed -n -e "$PLTCMD"
echo ====================PLT RELOCS LIBC.SO==============
readelf -Wr %{glibc_sysroot}%{_libdir}/libc-*.so | sed -n -e "$PLTCMD"
echo ====================PLT RELOCS END==================

run_ldso="%{glibc_sysroot}/%{_prefix}%{glibc_ldso} --library-path %{glibc_sysroot}/%{_libdir}"

# Show the auxiliary vector as seen by the new library
# (even if we do not perform the valgrind test).
LD_SHOW_AUXV=1 $run_ldso /bin/true

%if 0%{?_enable_debug_packages}
# Finally, check if valgrind runs with the new glibc.
# We want to fail building if valgrind is not able to run with this glibc so
# that we can then coordinate with valgrind to get it fixed before we update
# glibc.
%if %{with valgrind}
$run_ldso /usr/bin/valgrind --error-exitcode=1 \
	$run_ldso /usr/bin/true
# true --help performs some memory allocations.
$run_ldso /usr/bin/valgrind --error-exitcode=1 \
	$run_ldso /usr/bin/true --help >/dev/null
%endif
%endif

%endif


%pre -p <lua>
-- Check that the running kernel is new enough
required = '%{enablekernel}'
rel = posix.uname("%r")
if rpm.vercmp(rel, required) < 0 then
  error("FATAL: kernel too old", 0)
end

-- (1) Remove multilib libraries from previous installs.
-- In order to support in-place upgrades, we must immediately remove
-- all platform directories before installing a new glibc
-- version.  RPM only deletes files removed by updates near the end
-- of the transaction.  If we did not remove all platform
-- directories here, they may be preferred by the dynamic linker
-- during the execution of subsequent RPM scriptlets, likely
-- resulting in process startup failures.

-- Full set of libraries glibc may install.
install_libs = { "anl", "BrokenLocale", "c", "dl", "m", "mvec",
		 "nss_compat", "nss_db", "nss_dns", "nss_files",
		 "nss_hesiod", "pthread", "resolv", "rt", "SegFault",
		 "thread_db", "util" }

-- We are going to remove these libraries. Generally speaking we remove
-- all core libraries in the multilib directory.
-- For the versioned install names, the version are [2.0,9.9*], so we
-- match "libc-2.0.so" and so on up to "libc-9.9*".
-- For the unversioned install names, we match the library plus ".so."
-- followed by digests.
remove_regexps = {}
for i = 1, #install_libs do
  -- Versioned install name.
  remove_regexps[#remove_regexps + 1] = ("lib" .. install_libs[i]
                                         .. "%%-[2-9]%%.[0-9]+%%.so$")
  -- Unversioned install name.
  remove_regexps[#remove_regexps + 1] = ("lib" .. install_libs[i]
                                         .. "%%.so%%.[0-9]+$")
end

-- Two exceptions:
remove_regexps[#install_libs + 1] = "libthread_db%%-1%%.0%%.so"
remove_regexps[#install_libs + 2] = "libSegFault%%.so"

-- We are going to search these directories.
local remove_dirs = { "%{_libdir}/i686",
		      "%{_libdir}/i686/nosegneg",
		      "%{_libdir}/power6",
		      "%{_libdir}/power7",
		      "%{_libdir}/power8",
		      "%{_libdir}/power9",
		    }

-- Add all the subdirectories of the glibc-hwcaps subdirectory.
repeat
  local iter = posix.files("%{_libdir}/glibc-hwcaps")
  if iter ~= nil then
    for entry in iter do
      if entry ~= "." and entry ~= ".." then
        local path = "%{_libdir}/glibc-hwcaps/" .. entry
        if posix.access(path .. "/.", "x") then
          remove_dirs[#remove_dirs + 1] = path
        end
      end
    end
  end
until true

-- Walk all the directories with files we need to remove...
for _, rdir in ipairs (remove_dirs) do
  if posix.access (rdir) then
    -- If the directory exists we look at all the files...
    local remove_files = posix.files (rdir)
    for rfile in remove_files do
      for _, rregexp in ipairs (remove_regexps) do
	-- Does it match the regexp?
	local dso = string.match (rfile, rregexp)
        if (dso ~= nil) then
	  -- Removing file...
	  os.remove (rdir .. '/' .. rfile)
	end
      end
    end
  end
end

%post -p <lua>
%glibc_post_funcs
-- (1) Update /etc/ld.so.conf
-- Next we update /etc/ld.so.conf to ensure that it starts with
-- a literal "include ld.so.conf.d/*.conf".

local ldsoconf = "/etc/ld.so.conf"
local ldsoconf_tmp = "/etc/glibc_post_upgrade.ld.so.conf"

if posix.access (ldsoconf) then

  -- We must have a "include ld.so.conf.d/*.conf" line.
  local have_include = false
  for line in io.lines (ldsoconf) do
    -- This must match, and we don't ignore whitespace.
    if string.match (line, "^include ld.so.conf.d/%%*%%.conf$") ~= nil then
      have_include = true
    end
  end

  if not have_include then
    -- Insert "include ld.so.conf.d/*.conf" line at the start of the
    -- file. We only support one of these post upgrades running at
    -- a time (temporary file name is fixed).
    local tmp_fd = io.open (ldsoconf_tmp, "w")
    if tmp_fd ~= nil then
      tmp_fd:write ("include ld.so.conf.d/*.conf\n")
      for line in io.lines (ldsoconf) do
        tmp_fd:write (line .. "\n")
      end
      tmp_fd:close ()
      local res = os.rename (ldsoconf_tmp, ldsoconf)
      if res == nil then
        io.stdout:write ("Error: Unable to update configuration file (rename).\n")
      end
    else
      io.stdout:write ("Error: Unable to update configuration file (open).\n")
    end
  end
end

-- (2) Rebuild ld.so.cache early.
-- If the format of the cache changes then we need to rebuild
-- the cache early to avoid any problems running binaries with
-- the new glibc.

call_ldconfig()

-- (3) Update gconv modules cache.
-- If the /usr/lib/gconv/gconv-modules.cache exists, then update it
-- with the latest set of modules that were just installed.
-- We assume that the cache is in _libdir/gconv and called
-- "gconv-modules.cache".

update_gconv_modules_cache()

-- (4) On upgrades, restart systemd if installed.  "systemctl -q" does
-- not suppress the error message (which is common in chroots), so
-- open-code rpm.execute with standard error suppressed.
if tonumber(arg[2]) >= 2
   and posix.access("%{_prefix}/bin/systemctl", "x")
then
  if rpm.spawn ~= nil then
    rpm.spawn ({"%{_prefix}/bin/systemctl", "daemon-reexec"},
               {stderr="/dev/null"})
  else
    local pid = posix.fork()
    if pid == 0 then
      posix.redirect2null(2)
      posix.exec("%{_prefix}/bin/systemctl", "daemon-reexec")
    elseif pid > 0 then
      posix.wait(pid)
    end
  end
end

%posttrans all-langpacks -e -p <lua>
-- The old glibc-all-langpacks postun scriptlet deleted the locale-archive
-- file, so we may have to resurrect it on upgrades.
local archive_path = "%{_prefix}/lib/locale/locale-archive"
local real_path = "%{_prefix}/lib/locale/locale-archive.real"
local stat_archive = posix.stat(archive_path)
local stat_real = posix.stat(real_path)
-- If the hard link was removed, restore it.
if stat_archive ~= nil and stat_real ~= nil
    and (stat_archive.ino ~= stat_real.ino
         or stat_archive.dev ~= stat_real.dev) then
  posix.unlink(archive_path)
  stat_archive = nil
end
-- If the file is gone, restore it.
if stat_archive == nil then
  posix.link(real_path, archive_path)
end
-- Remove .rpmsave file potentially created due to config file change.
local save_path = archive_path .. ".rpmsave"
if posix.access(save_path) then
  posix.unlink(save_path)
end

%post gconv-extra -p <lua>
%glibc_post_funcs
update_gconv_modules_cache ()

%postun gconv-extra -p <lua>
%glibc_post_funcs
update_gconv_modules_cache ()

%files -f glibc.filelist
%{_sbindir}/ldconfig
%{_sbindir}/iconvconfig
%{_libexecdir}/getconf
%{_prefix}%{glibc_ldso}
%{_libdir}/libBrokenLocale.so.1
%if %{glibc_has_libanl}
%{_libdir}/libanl.so.1
%endif
%{_libdir}/libc.so.6
%{_libdir}/libdl.so.2
%{_libdir}/libm.so.6
%{_libdir}/libnss_compat.so.2
%{_libdir}/libnss_dns.so.2
%{_libdir}/libnss_files.so.2
%{_libdir}/libpthread.so.0
%{_libdir}/libresolv.so.2
%{_libdir}/librt.so.1
%{_libdir}/libthread_db.so.1
%if %{glibc_has_libutil}
%{_libdir}/libutil.so.1
%endif
%{_libdir}/libpcprofile.so
%{_libdir}/audit
%if %{glibc_has_libmvec}
%{_libdir}/libmvec.so.1
%endif
%ifarch %{ix86}
# Needs to be in glibc.i686 so that glibc-utils.x86_64 can use it.
%{_libdir}/libmemusage.so
%{_libdir}/libc_malloc_debug.so.0
%endif
%if %{buildpower10}
%{_libdir}/glibc-hwcaps
%endif
%verify(not md5 size mtime) %config(noreplace) /etc/ld.so.conf
%verify(not md5 size mtime) %config(noreplace) /etc/rpc
%dir /etc/ld.so.conf.d
%dir %{_libdir}/gconv
%dir %{_libdir}/gconv/gconv-modules.d
%verify(not md5 size mtime) %config(noreplace) %{_libdir}/gconv/gconv-modules
%verify(not md5 size mtime) %{_libdir}/gconv/gconv-modules.cache
%ifarch s390x
%verify(not md5 size mtime) %config(noreplace) %{_libdir}/gconv/gconv-modules.d/gconv-modules-s390.conf
%endif
%dir %attr(0700,root,root) /var/cache/ldconfig
%attr(0600,root,root) %verify(not md5 size mtime) %ghost %config(missingok,noreplace) /var/cache/ldconfig/aux-cache
%attr(0644,root,root) %verify(not md5 size mtime) %ghost %config(missingok,noreplace) /etc/ld.so.cache
%attr(0644,root,root) %verify(not md5 size mtime) %ghost %config(missingok,noreplace) /etc/gai.conf
# If rpm doesn't support %license, then use %doc instead.
%{!?_licensedir:%global license %%doc}
%license COPYINGv2 COPYINGv3 COPYING.LESSERv2 COPYING.LIB LICENSES

%files common
%{_bindir}/gencat
%{_bindir}/getconf
%{_bindir}/getent
%{_bindir}/iconv
%{_bindir}/ld.so
%{_bindir}/ldd
%{_bindir}/locale
%{_bindir}/localedef
%{_bindir}/pldd
%{_bindir}/sotruss
%{_bindir}/sprof
%{_bindir}/tzselect
%{_bindir}/zdump
%{_sbindir}/zic
%dir %{_datarootdir}/i18n
%dir %{_datarootdir}/i18n/locales
%dir %{_datarootdir}/i18n/charmaps
%dir %{_prefix}/lib/locale
%{_datarootdir}/locale/locale.alias
%{_prefix}/lib/locale/C.utf8

%files all-langpacks
%{_prefix}/lib/locale/locale-archive
%{_prefix}/lib/locale/locale-archive.real
%{_prefix}/share/locale/*/LC_MESSAGES/libc.mo

%files locale-source
%{_datarootdir}/i18n/locales
%{_datarootdir}/i18n/charmaps

%files devel
%{_includedir}/*
%if %{glibc_autorequires}
%attr(0755,root,root) %{_rpmconfigdir}/glibc.req
%{_fileattrsdir}/glibc.attr
%endif
%{_libdir}/*.o
%{_libdir}/libBrokenLocale.so
%if %{glibc_has_libanl}
%{_libdir}/libanl.a
%{_libdir}/libanl.so
%endif
%{_libdir}/libc.so
%{_libdir}/libc_nonshared.a
%{_libdir}/libdl.a
%{_libdir}/libg.a
%{_libdir}/libm.so
%{_libdir}/libmcheck.a
%{_libdir}/libpthread.a
%{_libdir}/libresolv.so
%{_libdir}/librt.a
%{_libdir}/libthread_db.so
%{_libdir}/libutil.a
%if %{glibc_has_libnldbl}
%{_libdir}/libnldbl_nonshared.a
%endif
%if %{glibc_has_libmvec}
%{_libdir}/libmvec.so
%endif
%ifarch x86_64
# This files are included in the buildroot for glibc32 below.
%exclude %{_includedir}/gnu/lib-names-32.h
%exclude %{_includedir}/gnu/stubs-32.h
%endif

%if %{with docs}
%files doc
%{_datarootdir}/doc
%{_infodir}/*.info*
%endif

%files static
%{_libdir}/libBrokenLocale.a
%{_libdir}/libc.a
%{_libdir}/libm.a
%{_libdir}/libresolv.a
%if %{glibc_has_libmvec}
%{_libdir}/libm-%{version}.a
%{_libdir}/libmvec.a
%endif

%files utils
%if %{without bootstrap}
%{_bindir}/memusage
%{_bindir}/memusagestat
%endif
%{_bindir}/mtrace
%{_bindir}/pcprofiledump
%{_bindir}/xtrace
%ifnarch %{ix86}
# Needs to be in glibc.i686 so that glibc-utils.x86_64 can use it.
%{_libdir}/libmemusage.so
%{_libdir}/libc_malloc_debug.so.0
%endif

%files -f gconv-extra.filelist gconv-extra
%verify(not md5 size mtime) %config(noreplace) %{_libdir}/gconv/gconv-modules.d/gconv-modules-extra.conf

%files -n nss_db
%{_bindir}/makedb
%{_libdir}/libnss_db.so.2
/var/db/Makefile
%files -n nss_hesiod
%{_libdir}/libnss_hesiod.so.2
%doc hesiod/README.hesiod
%files nss-devel
%{_libdir}/libnss_compat.so
%{_libdir}/libnss_db.so
%{_libdir}/libnss_hesiod.so

%if %{glibc_has_libnsl}
%files -n libnsl
%{_libdir}/libnsl.so.1
%endif

%if %{with benchtests}
%files benchtests
%{_libexecdir}/glibc-benchtests
%endif

%files -n compat-libpthread-nonshared
%{_libdir}/libpthread_nonshared.a

%if %{without bootstrap}
%files -n sysroot-%{_arch}-%{sysroot_dist}-glibc
%{sysroot_prefix}
%endif

%ifarch x86_64
%files -n glibc32
%{_includedir}/gnu/lib-names-32.h
%{_includedir}/gnu/stubs-32.h
%{_prefix}/lib/*.a
%{_prefix}/lib/*.o
%{_prefix}/lib/*.so*
%{_prefix}/lib/audit/*
%endif

%changelog
* Wed Dec 16 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-12
- Auto-sync with upstream branch master,
  commit 561f5d80ac95c0db4e4668692ea4af9725d790e2:
- SHARED-FILES: Fix CORE-MATH entries (Adhemerval Zanella)
- math: Sync erfc with CORE-MATH ea3793cc (Adhemerval Zanella)
- math: Sync atan2f with CORE-MATH f83ac5e3 (Adhemerval Zanella)
- AArch64: Make small-scale lookup conditional in SVE tanh (Thomas Daubney)
- AArch64: Fix inconsistent tie rounding in AdvSIMD pow(r) [BZ #35142] (Thomas Daubney)
- AArch64: Fix inconsistent tie rounding in AdvSIMD pow(r)f [BZ #35141] (Thomas Daubney)
- posix: Fix double free in re_copy_regs (BZ 35136, CVE-2026-145112) (DJ Delorie)
- stdio: add missing range check in access to printf modifier table (bug 35065) (Andreas Schwab)
- nscd: Copy IPv4/IPv6 keys to aligned stack buffers in readdhstbyaddr* (John David Anglin)
- scripts: Allow directory prefix in GDB breakpoint file output (John David Anglin)
- x86_64: Run tst-cet-legacy-1 with SHSTK available and assert that it is off (Hyungwon Kim)
- posix: fix wordexp to handle $[] like $(()) in all aspects (bug 35041) (Andreas Schwab)
- advisories/CVE-2026-146838: Fix grammar (Siddhesh Poyarekar)
- advisories: Fix minor issues in CVE-2026-146837 description (Siddhesh Poyarekar)
- LoongArch: Build tst-dlopen-abi-mod-* without stack protector (Adhemerval Zanella)
- AArch64: Vectorize AdvSIMD tan special case (Thomas Daubney)
- AArch64: Add fast path to AdvSIMD atan (Thomas Daubney)
- AArch64: Add fast path to SVE atan (Thomas Daubney)
- AArch64: Add fast path to SVE atanf (Thomas Daubney)
- AArch64: Add fast path to AdvSIMD atanf (Thomas Daubney)
- math: Use rsqrt from CORE-MATH (Adhemerval Zanella)
- linux: Check the OPEN_TREE_* constants in tst-mount-consts.py (Adhemerval Zanella)
- Add CLOCK_AUX and CLOCK_AUX_LAST from Linux 6.17 to bits/time.h (Adhemerval Zanella)
- nptl: Add __ prefix to the futex-internal.h functions (Adhemerval Zanella)
- linux: Add statmount and listmount (Adhemerval Zanella)
- linux: Add membarrier (Adhemerval Zanella)
- linux: Fix inverted memfd link check in tst-memfd_create (Igor Shevlyakov)
- elf: test ld.so --program-fd (Christian Brauner)
- elf: add ld.so --program-fd (Christian Brauner)
- elf: test AT_EXECFD consumption through a binfmt_misc 'O' handler (Christian Brauner)
- elf: load the main program from AT_EXECFD when run as a binfmt interpreter (Christian Brauner)
- elf/elf.h: Add missing PPC and PPC64 relocations from binutils (Aaron Merey)
- CVE-2026-148716: resolv: Handle overlong server responses with RES_NOAAAA (bug 35140) (Florian Weimer)
- resolv: Context leak and assert after res_nsend with RES_NOAAAA (bug 35149) (Florian Weimer)
- nscd: Run tst-nscd-basic in a network namespace (Aurelien Jarno)
- support: Link links-dso-program with -Wl,--no-as-needed (Aurelien Jarno)
- stdlib: Restore FAIL_UNSUPPORTED in test-bz22786 when allocation fails (John David Anglin)
- Publish advisory for CVE-2026-148716 (Siddhesh Poyarekar)
- localedata: bua_RU: week 7;19971130;1 -> week 7;19971130;4 to agree with ru_RU and CLDR [BZ #35122] (Mike FABIAN)
- localedata: add bua_RU locale (Vladimir Timofeev)
- nptl: Clamp stacksize to next mapping for _STACK_GROWS_UP in pthread_getattr_np (John David Anglin)
- linux: Do not rely on kernel include guard in bits/mman_ext.h (Adhemerval Zanella)
- nptl: Restore the caller's cancellation state in sem_open (BZ 35054) (Adhemerval Zanella)
- NEWS: Add entry about adding MTE support for malloc (Yury Khrustalev)
- LoongArch: Make greg_t 64-bit wide on LoongArch32 (caiyinyu)
- LoongArch: Drop nonexistent directory from ilp32 Implies (caiyinyu)
- LoongArch: Fix HP_TIMING_NOW on LoongArch32 (caiyinyu)
- LoongArch: Add bits/environments.h (caiyinyu)
- LoongArch: Fix fpregs offset in setjmp on LA32 (Deng Jianbo)
- posix: update wordexp-tst expected output (Andreas Schwab)
- posix: reject negative file descriptor in posix_spawn_file_actions_addfchdir (bug 35045) (Andreas Schwab)
- Remove ber_{DZ,MA} locales [BZ #35135] (Mike FABIAN)
- localedata: bs_BA: Fix postal address format (Semsudin Mekanic)
- localedata: bs_BA: Fix date, number, currency, name and telephone formats (Semsudin Mekanic)
- x86_64: Add CFI for rbx/r14 saves in libmvec wrappers [BZ #35128] (Andrew Gaul)
- x86_64: Fix CFI in libmvec wrapper macros [BZ #35128] (Andrew Gaul)
- riscv: Enable TOINT_INTRINSICS when USE_ROUND_BUILTIN is set (Julian Zhu)
- riscv: Add Zfa for the rounding functions (Julian Zhu)
- riscv: Add Zfa implementations for fmaximum and fminimum (Julian Zhu)
- riscv: Use builtins for the fmaximum and fminimum (Julian Zhu)
- elf: Bound program header and dynamic section reads in ldconfig (bug 35049) (JT Wang)
- elf: Remove the PT_INTERP case from ldconfig's process_elf_file (JT Wang)
- elf: Move the ldconfig test object builder to tst-ldconfig-elf.h (JT Wang)
- Update attribution for CVE-2026-146837 as per reporter's request (Siddhesh Poyarekar)
- Publish advisory for CVE-2026-146838 (Siddhesh Poyarekar)
- Publish advisory for CVE-2026-146837 (Siddhesh Poyarekar)
- Publish advisory for CVE-2026-145112 (Siddhesh Poyarekar)
- Publish advisory for CVE-2026-136270 (Siddhesh Poyarekar)
- intl: Add test for OUTPUT_CHARSET in AT_SECURE programs (CVE-2026-136270) (Ozgun Kultekin)
- intl: Ignore OUTPUT_CHARSET in AT_SECURE programs (CVE-2026-136270) (Ozgun Kultekin)
- nss: Free getaddrinfo results on cancellation (bug 35115) (Ignat Loskutov)
- Linux: Close the __check_pf netlink socket on cancellation (bug 35115) (Ignat Loskutov)
- Linux: Fix leak on realloc failure in make_request (Ignat Loskutov)
- kab_DZ: Fix collation [BZ #35117] (Mike FABIAN)
- posix: Fix wordexp word delimitation for empty expansions (Adhemerval Zanella)
- posix: Fix spurious wordexp WRDE_NOSPACE for empty expansions (BZ 34629) (Adhemerval Zanella)
- posix: Fix wordexp buffer overflow for $* without positional parameters [BZ #34608] (Adhemerval Zanella)
- AArch64: use FEXPA in SVE powf and powrf (Pierre Blanchard)
- AArch64: Sync __memset_sve_zva64 with AOR (Wilco Dijkstra)
- malloc: Fix pvalloc rounding in libc_malloc_debug [BZ #35034] (Avinal Kumar)
- LoongArch: Reject DSOs with incompatible floating-point ABI (Deng Jianbo)
- Revert "LoongArch: Reject DSOs with incompatible floating-point ABI" (caiyinyu)
- LoongArch: Reject DSOs with incompatible floating-point ABI (Deng Jianbo)
- Fix MB_CUR_MAX in locales with stateful converters. [BZ #35092] (Bruno Haible)
- riscv: Handle character conversion in RVV strrchr (Jin Ma)
- CVE-2026-121757: Avoid advancing read pointer twice on UHC/CP949 decode error (bug 35016) (Florian Weimer)
- linux: Add cachestat (Adhemerval Zanella)
- linux: Add listns (Adhemerval Zanella)
- linux: Add ioprio_get and ioprio_set (Adhemerval Zanella)
- linux: Add memfd_secret (Adhemerval Zanella)
- linux: Add quotactl_fd (Adhemerval Zanella)
- linux: Add file_getattr and file_setattr (Adhemerval Zanella)
- linux: Add setxattrat, getxattrat, listxattrat, and removexattrat (Adhemerval Zanella)
- linux: Add open_tree_attr (Adhemerval Zanella)
- linux: Add fchroot (Adhemerval Zanella)
- Use Linux 7.3 in build-many-glibcs.py (Adhemerval Zanella)
- Update kernel version to 7.3 in header constant tests (Adhemerval Zanella)
- Add FD_INVALID from Linux 6.17 to bits/fcntl-linux.h (Adhemerval Zanella)
- Add PTRACE_SET_SYSCALL_INFO from Linux 6.16 to sys/ptrace.h (Adhemerval Zanella)
- Add TCP_AO_* and TCP_IS_MPTCP from Linux 6.7 and 6.10 to netinet/tcp.h (Adhemerval Zanella)
- powerpc: Add new HWCAP2 definitions from Linux 7.3 (Adhemerval Zanella)
- Add new AArch64 HWCAP3 definitions from Linux 7.2 to bits/hwcap.h (Adhemerval Zanella)
- Add new constants from Linux 7.2 and 7.3 to bits/fcntl-linux.h (Adhemerval Zanella)
- Add OPENAT2_REGULAR from Linux 7.2 to bits/openat2.h (Adhemerval Zanella)
- Add EFTYPE from Linux 7.2 to bits/errno.h (Adhemerval Zanella)
- Update syscall lists for Linux 7.3 (Adhemerval Zanella)
- manual: Clarify the integer ranges used by fromfp [BZ #35094] (Christian Sagstetter)
- scripts: Add cve-fix-branches.py (Adhemerval Zanella)
- tests: Fix elf/list-tunables (Yury Khrustalev)
- malloc: Add realloc_zero tunable (Wilco Dijkstra)
- iconvdata: Use pending base character state in IBM1390, IBM1399 encoders (bug 35036) (JT Wang)
- iconv: ISO-2022-CN: fix SS2 handling with //IGNORE (bug 35025) (JT Wang)
- iconv: ISO-2022-CN-EXT: fix SS2 error position (bug 35025) (JT Wang)
- misc: Report insufficient fcvt_r buffer space (Muhammed Sariyildiz)
- localedata: Fix currency symbol position for eu_ES and gl_ES [BZ #34762] (Avinal Kumar)
- GLIBC-SA-2026-0032: Update with fixed commits (Florian Weimer)
- SHARED-FILES: Update AOR math paths (Pierre Blanchard)
- sparc64: Regenerate configure with autoconf 2.73 (Stian Halseth)
- hurd: Do not fail kill (SIGKILL) on an exiting process [BZ #35083] (ajrojas)
- localedata: Add en_BD locale (Omi Azad)
- Remove locale support:
  - ber_DZ (Berber)
  - ber_MA (Berber)

- Add locale support:
  - bua_RU (Buriat)
  - en_BD (English)

- Allow test failures:
  - string/test-strrchr (https://sourceware.org/bugzilla/show_bug.cgi?id=35167)

* Tue Dec 01 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-11
- Auto-sync with upstream branch master,
  commit 8fbc272fe8f1970ab1d1bbda83dca8398c478f7c:
- hurd: gethostid: Fix reading /etc/hostid. (Yelninei)
- riscv: Avoid zero VL on RVV memset exit (Jin Ma)
- stdlib: Avoid abort PLT from compiler-rt (Adhemerval Zanella)
- stdlib: Fix __libc_message_impl iovec overflow check (BZ 35022) (Adhemerval Zanella)
- stdlib: Avoid abort PLT with clang (Adhemerval Zanella)
- Makerules: Remove the Clang tgmath.h dependency with a sysroot prefix (Adhemerval Zanella)
- linux: Fix tst-tcgetattr-stack build with clang (Adhemerval Zanella)
- add check to 2 GB limit in libc fd-write and fd-read (Ahmed Khider)
- htl: Fix pthread_once hang and qsort leak if callback throws [BZ #35066] (ajrojas)
- Fix d_fmt to use 4-digit year for NZ, AU, and NU [BZ #33760] (Mike FABIAN)
- aarch64: tests: Add marking of asm tests (Yury Khrustalev)
- nptl: Propagate kernel EDEADLK and clear robust list on PI mutex deadlock (Adhemerval Zanella)
- Add a script to check whether week, first_weekday, first_workday in glibc agrees with CLDR. (Mike FABIAN)
- localedata: Fix `week`, `first_weekday`, `first_workday` in all locales to agree with CLDR (Mike FABIAN)
- aarch64: Use canonical type for ifunc resolver arguments (Yury Khrustalev)
- Rules: Add check for test tunables in *-ENV (Yury Khrustalev)
- tests: x86: Use new tunable handling (Yury Khrustalev)
- riscv: Skip vector code for zero length in RVV mem/str routines (Anton Blanchard)
- math: Sync erfc with CORE-MATH ac1993d8 (BZ 35052) (Adhemerval Zanella)
- math: Do not set signgam in lgammaf@GLIBC_2.23 (BZ 35053) (Adhemerval Zanella)
- math: Check the control lanes in the libmvec tests (Adhemerval Zanella)
- math: Add +/-1 to the libmvec lane control values (Adhemerval Zanella)
- math: Test vector pow with a qNaN base and zero exponent (Adhemerval Zanella)
- math: Test libmvec functions with mixed vector lanes (Adhemerval Zanella)

* Wed Nov 25 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-10
- Auto-sync with upstream branch master,
  commit 685fe0f8007a4d964ae39e69da8411045f8cf705:
- stdio-common: don't truncate return value in __wprintf_buffer_as_file_overflow (bug 35044) (Andreas Schwab)
- GLIBC-SA-2026-0030: update based on submitter feedback (Siddhesh Poyarekar)
- posix: Fix double free after allocation failure in glob (BZ 34993) (Adhemerval Zanella)
- elf: Bound note parsing in ldconfig PT_GNU_PROPERTY handling [BZ #34954] (JT Wang)
- conform: add ISO23 data for time.h (Andreas Schwab)
- conform: add ISO23 data for uchar.h (Andreas Schwab)
- conform: add ISO23 data for math.h, tgmath.h (Andreas Schwab)
- conform: add ISO23 data for float.h (Andreas Schwab)
- conform: add ISO23 data for fenv.h (Andreas Schwab)
- conform: don't expect macros for new C23 keywords (Andreas Schwab)
- tests: elf: Fix flakiness of the tst-decorate-maps test (Yury Khrustalev)
- malloc: Cleanup clear_memory (Wilco Dijkstra)
- malloc: Improve realloc (Wilco Dijkstra)
- iconvdata: IBM1390/IBM1399 encoders read past input bounds (bug 34914) (Andreas Schwab)
- SECURITY.md: Document trusted and untrusted inputs (Adhemerval Zanella)
- Makefiles: Fix make check warnings (Yury Khrustalev)
- LoongArch: Remove unused stack space in _dl_runtime_profile (Deng Jianbo)
- LoongArch: Fix LD_AUDIT in _dl_runtime_profile (Deng Jianbo)
- hurd: Fix CEOL when <unistd.h> is not included before <sys/ioctl.h> (Samuel Thibault)
- LoongArch: Remove deprecated v0/v1 register aliases (mengqinggang)
- elf: Run tst-rtld-* and tst-nolink-libc-* tests through test-wrapper (Adhemerval Zanella)
- powerpc: Fix stack buffer overflow in loader error messages (bug 34541) (Adhemerval Zanella)
- advisories: Publish CVE-2026-126765 advisory (Adhemerval Zanella)
- Makerules: fix configure regeneration in subdirs (Andreas Schwab)
- locale: Fix buffer overflow for long wide strings (bug 34904) (Mathis Huron)
- advisories: add first affected version for GLIBC-SA-2026-0015 (Rolf Eike Beer)
- advisories: add first affected version for GLIBC-SA-2026-0016 (Rolf Eike Beer)
- advisories: add more fix versions (Rolf Eike Beer)
- sparc64: Check whether the compiler supports -fcall-used-g6 (Stian Halseth)
- riscv: Terminate the frame-pointer chain at entry points [BZ #34950] (Tommy Chen)
- Linux: Start misc/tst-sched_setattr-thread with SCHED_OTHER (Florian Schmaus)
- Advisory for CVE-2026-124024 (Siddhesh Poyarekar)
- Advisory for CVE-2026-121758 (Siddhesh Poyarekar)
- Advisory for CVE-2026-121757 (Siddhesh Poyarekar)
- iconv: ISO-2022-CN-EXT: fix SO handling without a designation (bug 34774) (JT Wang)

* Wed Nov 25 2026 Yaakov Selkowitz <yselkowi@redhat.com> - 2.44.9000-9
- Do not build POWER10 multilib on RHEL 11

* Tue Nov 17 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-8
- Auto-sync with upstream branch master,
  commit fcd0fc872fbbfaf6d0048957d037e28681af83a3:
- manual: Document --enable-kernel=5.1 for CONFIG_COMPAT_32BIT_TIME=n (Adhemerval Zanella)
- linux: remove time64 redirects for __TIMESIZE=64 architectures (Arnd Bergmann)
- linux: consistently use time64 syscalls if available (Arnd Bergmann)
- support: test futex_time64 syscall instead of time32 one (Arnd Bergmann)
- nptl: use futex_time64 for lll_futex_syscall() if possible (Arnd Bergmann)
- Regenerate configure with autoconf 2.73 (Florian Weimer)
- Makefile: Add update-configure target (Florian Weimer)
- Autoconf updates for autoconf 2.73 and earlier versions (Florian Weimer)
- stdio-common: Fix double null terminator in wide scanf %%s and %%[ (BZ 34989, CVE-2026-115819) (Adhemerval Zanella)
- AArch64: Fix libmvec archive member collisions [BZ #34946] (Pierre Blanchard)
- posix: Fix double free after allocation failure in regcomp and regexec (BZ 34991, CVE-2026-100290) (Adhemerval Zanella)
- posix: Fix check_matching return value on allocation failure (bug 34949) (Yuvraj Opawat)
- iconvdata: sort Makefile variable (Andreas Schwab)
- malloc: Fix mremap_chunk statistics [BZ #34706] (Wilco Dijkstra)
- advisories: Publish CVE-2026-100290 advisory (Adhemerval Zanella)
- advisories: Publish CVE-2026-115819 advisory (Adhemerval Zanella)
- LoongArch: Fix tst-gnu2-tls2 register checks (Deng Jianbo)
- LoongArch: Fix LSX compiler capability check (Deng Jianbo)

* Tue Nov 10 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-7
- Auto-sync with upstream branch master,
  commit 7510a659b83bedc45560d4405054f2709a8bdf95:
- io: Fix silent readdir failures in ftw/nftw (BZ 33085) (Adhemerval Zanella)
- sparc64: Add nop before __start_context to stop unwinding [BZ #34978] (Stian Halseth)
- x86_64: Fix strncpy and strncat overflow calls without multiarch (Adhemerval Zanella)
- x86_64: Fix memcpy compat symbol in the page-unrolled memmove (Adhemerval Zanella)
- elf: Set the library path for tst-ptrguard-static-dlopen (BZ 34966) (Adhemerval Zanella)
- aarch64: Fix SVE tanf mixed-lane results [BZ #34922] (Dylan Fleming)
- aarch64: Fix SVE log1pf special case results [BZ #34940] (Dylan Fleming)
- aarch64: Fix SVE log1p helper mixed-lane shortcut [BZ #34923] (Dylan Fleming)
- linux: Implement unshare in C (BZ 34917) (Adhemerval Zanella)
- linux: Implement remap_file_pages in C (BZ 34917) (Adhemerval Zanella)
- linux: Implement pkey_alloc in C (BZ 34917) (Adhemerval Zanella)
- linux: Implement mprotect in C (BZ 34917) (Adhemerval Zanella)
- x86_64: Extend 32-bit syscall arguments to the full register (BZ 34917) (Adhemerval Zanella)
- AArch64: Minor ifunc list cleanup (Wilco Dijkstra)
- advisories: Fix invalid data (Siddhesh Poyarekar)
- configure: Fix typo in a comment (Yury Khrustalev)
- math: Use stdbit.h instead of builtin in fmodf (Adhemerval Zanella)
- math: Use stdbit.h for remaining builtins in math_config.h (Adhemerval Zanella)
- math: Relax the fast-math gate for vector math declarations (Philipp Tomsich)
- allow-failures.txt: Handle test names containing . and + (Florian Weimer)
- s390: Fix missing early-clobber in __to_generic_vx [BZ #34952] (Florian Fuchs)

* Thu Nov 05 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-6
- Auto-sync with upstream branch master,
  commit a9a746e4af7aac370937a88d5483cc72c5198602:
- advisories: Fix up some formatting nits (Siddhesh Poyarekar)
- advisories: Fix spelling in GLIBC-SA-2026-0026 (Carlos O'Donell)
- Publish CVE-2026-122054 advisory (Carlos O'Donell)
- aarch64: tests: Fix MTE tests compilation failure with -mcpu=native (Yury Khrustalev)
- nss: Fix NUL terminator handling in __nss_readline whitespace strip [BZ #34765] (Avinal Kumar)
- nss: Fix getnameinfo NI_IDN memory leak on EAI_OVERFLOW (XiaoLei Wu)
- intl: Restrict path traversal when using LANGUAGE env var [BZ #17142, CVE-2026-84243] (Avinal Kumar)
- RISC-V: Document that PR_RISCV_V_SET_CONTROL is unsupported (Palmer Dabbelt)
- elf: Add a zero terminator to the .eh_frame section of ld.so (Adrian Ratiu)
- elf: Do not over-align __FRAME_END__ in sofini.c (Adrian Ratiu)
- Makefile: Fix elf/tst-trace tests (Yury Khrustalev)
- hurd: Fix spawni adding . to PATH [BZ #34932] (Samuel Thibault)
- Add check-cxx-linkage test for installed headers (Adhemerval Zanella)
- misc: Add __BEGIN_DECLS/__END_DECLS to generic sys/swap.h (Adhemerval Zanella)
- mips: Add __BEGIN_DECLS/__END_DECLS to fpu_control.h (Adhemerval Zanella)
- loongarch: Add __BEGIN_DECLS/__END_DECLS to fpu_control.h (Adhemerval Zanella)
- alpha: Add __BEGIN_DECLS/__END_DECLS to bits/fenv.h (Adhemerval Zanella)
- Move internal err, error, and argp prototypes under !_ISOMAC (Adhemerval Zanella)
- nptl_db: Add __BEGIN_DECLS/__END_DECLS to thread_db.h (Adhemerval Zanella)
- scripts: Check multiple inclusion in check-installed-headers.sh (Adhemerval Zanella)
- linux: Add C++ and multiple inclusion guards to sys/pidfd.h (BZ 34752) (Adhemerval Zanella)
- AArch64: Preserve SVE pow/powf base magnitude across lanes [BZ #34921] (Pierre Blanchard)
- AArch64: Fix SVE pow and powf negative-base predication [BZ #34920] (Pierre Blanchard)
- malloc: Preserve errno in tcache_free_init [BZ #34890] (Wilco Dijkstra)
- AArch64: Improve memcpy performance of 96-128 bytes (Wilco Dijkstra)
- Publish CVE-2026-84243 advisory (Adhemerval Zanella)
- x86/string: Fix overflow issue in memrchr-evex [BZ #34771] (Noah Goldstein)
- LoongArch: Get cache information through sysconf (Deng Jianbo)
- include: add an internal stdckdint.h header (Collin Funk)
- nss: Remove redundant seeks in fget*ent [BZ #31936] (Shamil Abdulaev)
- aarch64: Do not remap writable segments to enable BTI (Adhemerval Zanella)
- math: Make rsqrtf correctly rounded (Adhemerval Zanella)
- x86/string: Make page-unrolled memmove default for Intel processors (Noah Goldstein)
- x86/string: Add version of memmove with page unrolled large impl (Noah Goldstein)
- x86/string: Use simpler approach for large memcpy [BZ #32475] (Noah Goldstein)
- x86/string: Factor out large memmove implemention to seperate file (Noah Goldstein)
- elf: ld.so: Fix printing main program name (Yury Khrustalev)
- AArch64: Enable SVE2 only if SVE is also enabled (Wilco Dijkstra)
- arm: Fix typo in swapcontext.S comment (Kyle Fick)
- io: Reject fts_open root arguments longer than USHRT_MAX (BZ 34782) (Adhemerval Zanella)
- io: Fix fts_pathlen overflow for paths longer than USHRT_MAX (BZ 34782) (Ahelenia Ziemiańska)
- io: Fix fts_set FTS_FOLLOW in a physical walk (BZ 34775) (Adhemerval Zanella)
- io: Fix fts FTS_CWDFD return from a followed directory (BZ 34781) (Adhemerval Zanella)
- configure: Fix have-no-error-execstack substitution (Adhemerval Zanella)
- aarch64: Return with ret from the la_pltexit path of _dl_runtime_profile (Adhemerval Zanella)
- Makefile.in: Run the build directory goals serially (BZ 34699) (Adhemerval Zanella)
- x86: Bound Hygon non-temporal threshold [BZ #34875] (Wang Lei)
- misc: Fix typos in comments (Yury Khrustalev)
- AArch64: Fix AOR string mappings in SHARED-FILES (Pierre.Blanchard@arm.com)
- AArch64: Update recorded AOR revisions for SVE math (Pierre.Blanchard@arm.com)
- stdio-common: Reduce printf_spec padding (Shamil Abdulaev)
- io: Reduce ftw_frame padding (Shamil Abdulaev)
- elf: Move _dl_find_object updates out of dl_load_tls_lock (Aliaksei Kandratsenka)
- elf: Handle _dl_find_object_update failure in dlopen [BZ #34769] (Aliaksei Kandratsenka)
- elf: Correctly count nloaded in dl_iterate_phdr [BZ #22277] (Aliaksei Kandratsenka)
- elf: Avoid rare out-of-bounds read in _dl_find_object [BZ #34768] (Aliaksei Kandratsenka)
- htl: cap __pthread_timedblock timeouts (Samuel Thibault)
- manual: document audit interface (DJ Delorie)
- Makefile: Support installing scripts without building all of Glibc (Yury Khrustalev)
- malloc: aarch64: Add MTE memory tagging (Muhammad Kamran)
- malloc: aarch64: Add MTE ifunc resolvers (Muhammad Kamran)
- malloc: Add sysdep hook for user allocation size alignment (Muhammad Kamran)
- conform: sort Makefile (Andreas Schwab)
- conform: enable checking for POSIX2024 and XOPEN2K24 (Andreas Schwab)
- htl: Detect rwlock maximum number of readers exceeded (Samuel Thibault)
- htl: increase maximum number of readers (Samuel Thibault)
- conform: add memmem, strlcpy, strlcat to string.h data (Andreas Schwab)
- conform: add POSIX2024 and XOPEN2K24 definitions to the checking scripts (Andreas Schwab)
- conform: derive POSIX.1-2024 data from C17 (Andreas Schwab)
- aarch64: Vectorise AdvSIMD fp32 tanf special case (Dylan Fleming)
- math: add missing term -x^11/11! to TAYLOR_SIN comment (Zhuxuan Huang)
- benchtests: Add workloads to rsqrt (Adhemerval Zanella)
- benchtests: Add workloads to rsqrtf (Adhemerval Zanella)
- nptl: Fix lost wake-up in robust mutex ENOTRECOVERABLE path (BZ 34724) (Adhemerval Zanella)
- sparc: Export sparc64 setcontext with weak_alias [BZ #34669] (Stian Halseth)
- linux: Do not return stack garbage in sparc tcgetattr c_cc [BZ #34734] (Stian Halseth)
- x86-64: Remove XFD handling from <sys/platform/x86.h> (bug 34742) (Florian Weimer)
- conform: add wcslcpy, wcslcat to wchar.h data (Andreas Schwab)
- malloc: Minor cleanup (Wilco Dijkstra)
- inet: Fix article typo in inet_ntop comment (Jannes vagenende)
- riscv: Avoid R_RISCV_JAL for __sigjmp_save (Mingliang Liu)
- posix: expose pipe2 under _POSIX_C_SOUCE >= 202405 (bug 34746) (Andreas Schwab)
- LoongArch: Use aligned memcpy/memmove in static symbol redirection (Deng Jianbo)
- doc: fix SECURITY.md typos (Paul Eggert)

* Tue Oct 13 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-5
- Auto-sync with upstream branch master,
  commit 81ac10977d3c0c4291838bb0e220eeb670bfc90d:
- hurd: Re-fix SA_RESETHAND for SIGILL/SIGTRAP (Samuel Thibault)
- hurd: Do not pass MSG_NOSIGNAL to socket translators (Samuel Thibault)
- hurd: Fix extra localplt (Samuel Thibault)
- hurd: Preserve the euid/egid in seteuids/setgroups. (Yelninei)
- hurd: seteuids: Change size argument to size_t. (Yelninei)
- hurd: seteuids: Specify MACH_MSG_TYPE_COPY_SEND. (Yelninei)
- Remove gethostname from sysdeps/unix/syscalls.list (Matt Turner)
- posix: Use PROT_READ for tst-mmap address probe (Muhammad Kamran)
- nptl: Release robust mutex after trylock returns ENOTRECOVERABLE (BZ #27458) (後藤　遼(新製品開発3))
- test-installation: skip libnsl (Xi Ruoyao)
- test-installation: skip libunwind (Xi Ruoyao)
- test-installation: skip empty static libraries (Xi Ruoyao)
- test-installation: skip nss_{dns,files} (Xi Ruoyao)
- test-installation: fix libgcc_s reference (Xi Ruoyao)
- test-installation: remove the reference to libdb1 (Xi Ruoyao)
- treewide: remove remnants of libnss_ldap (Xi Ruoyao)
- test-installation: refactor skipping the unwanted libraries (Xi Ruoyao)
- AArch64: Add SVE2 strlen (Wilco Dijkstra)
- math: Fix misspelled entries in flt-32 libm-test-ulps (Adhemerval Zanella)
- <wchar.h>: Define __CORRECT_ISO_CPP_WCHAR_H_PROTO for Clang [BZ #34692] (Liviu Nicoara)
- libio: Use __wunderflow in _IO_getwline_info (Shamil Abdulaev)
- advisories: Fix GLIBC-SA-2026-0024 (CVE-2026-97399) (Sachin Monga)
- hurd: Fix xfailing tst-pututxline and tst-arc4random-fork (Samuel Thibault)
- realloc: Fix mmap non-mremap reallocation case [BZ #34697] (Samuel Thibault)
- powerpc: Fix one byte overread in strncasecmp (bug 34683, CVE-2026-97399) (Sachin Monga)
- hurd: support calls to getuid before _hurd_ports is initialised (Mike Kelly)

* Tue Sep 29 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-4
- Auto-sync with upstream branch master,
  commit cbf59b836645b6ac69ad8c47a560598bc4942ecc:
- CVE-2026-89092: nscd: replace alloca with malloc in aicache, hstcache (DJ Delorie)
- elf: Only build THP tests for ABIs that define THP-PAGE-SIZE (Adhemerval Zanella)
- posix: Add POSIX posix_spawn_file_actions_add{,f}chdir (Adhemerval Zanella)
- Revert "posix: Add POSIX aliases to some spawn functions" (BZ 34437) (Adhemerval Zanella)
- elf: Consume hex arguments in _dl_exception_create_format length pass (Adhemerval Zanella)
- math: Use cbrt from CORE-MATH (Adhemerval Zanella)
- benchtests: Add workloads to cbrt (Adhemerval Zanella)
- elf: Fix tunable comma iterator (Daniel Fellows)
- posix: Use mmap for address alignment check in tst-mmap (Muhammad Kamran)
- dirent: Restore padding in tst-getdents64 (Muhammad Kamran)
- Publish CVE-2026-97399 advisory (Siddhesh Poyarekar)
- AArch64: Add SVE2 memchr (Wilco Dijkstra)
- nptl: Isolate tst-setuid-eagain RLIMIT_SIGPENDING accounting in a user namespace (Adhemerval Zanella)
- string: Drop always_inline from tst-xbzero-opt [BZ #23130] (Stian Halseth)
- soft-fp: fix sticky bit in _FP_MUL_MEAT_2_120_240_double [BZ #34640] (Stian Halseth)
- Update to Unicode 18.0.0 [BZ #34648] (Mike FABIAN)
- s390: Load stackpointer once in ____longjmp_chk. [BZ #34622] (Stefan Liebler)
- s390: Call __setcontext directly in __makecontext_ret [BZ #34621] (Stefan Liebler)
- s390: Don't store thread-pointer to ucontext-struct with get/swapcontext. [BZ #34620] (Stefan Liebler)

* Thu Sep 24 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-3
- Auto-sync with upstream branch master,
  commit 04a3995650ec181e98b768fef59f1ad228a87be5:
- advisories: fix tag for CVE in SA-2026-0023 (Rolf Eike Beer)
- Update CVSSv3.1 score for GLIBC-SA-2026-0022 (Carlos O'Donell)
- Publish CVE-2026-95818 advisory (Carlos O'Donell)
- Publish CVE-2026-86805 advisory (Carlos O'Donell)
- elf: Fix ld.so SIGSEGV in trace mode with unresolved TLS symbols (BZ 34532) (Adhemerval Zanella)
- nptl: Retry SIGSETXID delivery on EAGAIN in setxid (bug 21108) (Adhemerval Zanella)
- math: Sync tgamma with CORE-MATH (Adhemerval Zanella)
- math: Sync exp10m1f with CORE-MATH (Adhemerval Zanella)
- math: Sync acosf with CORE-MATH (Adhemerval Zanella)
- math: Sync lgamma with CORE-MATH (Adhemerval Zanella)
- Fix d_t_fmt and date_fmt in en_SE [BZ #34635] (Mike FABIAN)
- stdlib: Don't call clearenv from __libc_setenv_freemem (Mark Wielaard)
- Publish CVE-2026-8674 advisory (Adhemerval Zanella)
- malloc: Improve calloc [BZ #34582] (Wilco Dijkstra)
- x86-64: Link tst-shstk-legacy-1{f,g} with -Wl,--no-as-needed (H.J. Lu)
- Revert "linux: Add __libc_procmaps_iterate" (Adhemerval Zanella)
- Revert "linux: Use __libc_procmaps_iterate on __readonly_area_fallback" (Adhemerval Zanella)
- Revert "nptl: Use __libc_procmaps_iterate on pthread_getattr_np" (Adhemerval Zanella)
- Revert "nptl: Fall back to AT_EXECFN on __pthread_main_stack without /proc" (Adhemerval Zanella)
- Revert "nptl: Account for the stack guard gap on pthread_getattr_np (BZ 34637)" (Adhemerval Zanella)
- Mark swapcontext returns_twice by default [BZ #23130] (Stian Halseth)
- libio: validate the wide vtable via a bounds-checked index (Alessandro Schino)
- resolv: Fix assertion failure on search list truncation [BZ 31026, CVE-2026-8674] (Adhemerval Zanella)
- nptl: Account for the stack guard gap on pthread_getattr_np (BZ 34637) (Adhemerval Zanella)
- nptl: Fall back to AT_EXECFN on __pthread_main_stack without /proc (Adhemerval Zanella)
- nptl: Use __libc_procmaps_iterate on pthread_getattr_np (Adhemerval Zanella)
- linux: Use __libc_procmaps_iterate on __readonly_area_fallback (Adhemerval Zanella)
- linux: Add __libc_procmaps_iterate (Adhemerval Zanella)
- linux: Add buffer argument and line truncation to __libc_procutils_read_file (Adhemerval Zanella)
- Publish CVE-2026-80489 advisory (Carlos O'Donell)
- Publish CVE-2026-77117 advisory (Carlos O'Donell)
- Publish CVE-2026-19542 advisory (Adhemerval Zanella)
- Publish CVE-2026-19499 advisory (Adhemerval Zanella)
- math: Update tanh from CORE-MATH (revision dbd377a9) (Adhemerval Zanella)
- io: Reject an empty path list on fts_open [BZ #25434] [BZ #34610] (Adhemerval Zanella)
- malloc: Reject the top chunk in mem2chunk_check (Magnus Lindholm)
- aarch64: Add MTE mode tunable (Yury Khrustalev)
- elf: Do not load cache extensions from an old-format ld.so.cache [BZ #34600] (Shamil Abdulaev)
- Publish CVE-2026-89092 advisory (Siddhesh Poyarekar)
- x86: Set AVX10 active only if XMM/YMM/ZMM are supported (H.J. Lu)
- time: handle ^ and # modifiers with %Z in wcsftime (bug 34611) (Andreas Schwab)
- x86: Detect APX_NCI_NDD_NF (H.J. Lu)
- math: let architectures signal underflow after narrowing (Matt Turner)
- locale: fix memory leaks in write_locales and write_charmaps (Ruslan Valiyev)
- math: Set errno to ERANGE for logb (+-0) [BZ #6793] (Shamil Abdulaev)
- alpha: Use a comdat group for the shared divide-by-zero handler [BZ #20543] (Matt Turner)
- nptl: Skip pretty-printer tests without python3 [BZ #34507] (Hemanth Kumar M D)
- Record CVE-2026-18374 fix (Florian Weimer)
- libio: Add test for fopen with an empty ", ccs=" value [BZ #34574] (Shamil Abdulaev)
- libio: Fix CVE-2026-18374 heap buffer overflow in ccs= handling (Dongkyun Son)
- getrusage: Add smoke test for getrusage (Ondrej Marek)
- powerpc: Restore NULL check on _rtld_global_ro in INIT_ARCH [BZ #34503] (Michael Pfeifroth)
- stdio-common: Skip the a and A conversions for the IBM extended format (Matt Turner)
- stdio-common: Handle subnormal values in the printf format tests (Matt Turner)
- stdio-common: Add printf format tests for the a and A conversions (Matt Turner)
- stdio-common: Add printf format tests for the b and B conversions (Matt Turner)
- stdio-common: Verify printf format tests with Python rather than AWK (Matt Turner)
- hurd: Make __file_name_lookup_at apply upmask for O_TMPFILE (BZ 34493) (Samuel Thibault)
- hurd: Make readlinkat check bogus length returned by translator (BZ 34504) (Samuel Thibault)
- hurd: Fix setreuid/setregid setting saved ID to new effective ID (BZ 34505) (Samuel Thibault)
- stdlib, wcsmbs: Add missing __nonnull to strto*/wcsto* [BZ #33053] (Shamil Abdulaev)
- elf: Open the normalized $ORIGIN rpath in AT_SECURE programs (BZ 34360) (Adhemerval Zanella)
- test: Fix tst-personality (Yury Khrustalev)
- manual: adjust reference to man-pages following proc(5) split-up (Collin Funk)
- Updates udp.h from Linux 6.19 to netinet/udp.h (Jiayuan Chen)
- nptl: Test case for bug 34546 (Florian Weimer)
- nptl: Use FAIL_UNSUPPORTED in init_tpp_test in tst-tpp.h (Florian Weimer)
- nptl: Revert TPP updates on pthread_mutex_*lock failure (bug 34546) (Florian Weimer)
- nptl: Fix test error reporting in CHECK_TPP_PRIORITY in tst-tpp.h (Florian Weimer)
- nptl: Revert robust list head on pthread_mutex_timedlock failure (bug 34542) (Florian Weimer)
- nptl: Treat negative times as timed out in PI futex locking (bug 34543) (Florian Weimer)
- stdio-common: Keep trailing zeros where %#g rounds into a new decade (BZ 34578) (Matt Turner)
- stdio-common: Iterate over the huge width for one printf function only (Matt Turner)
- elf: Remove dead l_need_tls_init static-TLS init path (Adhemerval Zanella)
- elf: Remove __chk_fail from dl-minimal.c (Adhemerval Zanella)
- elf: Allow RPATH/RUNPATH for static-pie (BZ 33326) (Adhemerval Zanella)
- Fix assert during static startup (BZ 33326) (Adhemerval Zanella)
- Use _dl_writev on __libc_message_impl (Adhemerval Zanella)
- nptl: Add __raise_direct (Adhemerval Zanella)
- tst-backtrace5: split long line (Samuel Thibault)
- tst-backtrace5: Fix on hurd (Samuel Thibault)
- fcntl: drop nonnull attribute for openat, openat2's path argument [BZ #34313] (Sam James)
- io: drop nonnull attribute for fchmodat, faccessat, fchownat's path argument [BZ #34313] (Sam James)
- hurd: Move SINGLE_THREAD_P / RTLD_SINGLE_THREAD_P to single-thread.h (Samuel Thibault)
- stdlib: merge some tests from gnulib (Collin Funk)
- nptl: Propagate EDEADLK from FUTEX_LOCK_PI for errror-checking mutexes (Moritz Klammler)
- advisories: fix typo in README (Rolf Eike Beer)
- Use __attribute_optimization_barrier__ for the remaining noclone users (Matt Turner)
- io: Do not alias fts and fts64 when inode types differ (Magnus Lindholm)
- Use FAIL_UNSUPPORTED more (Sam James)
- iconvdata: Test case for bug 34556, bug 34568 (Florian Weimer)
- iconvdata: EUC_JISX0213 decoding lacks pending character reset (CVE-2026-80489) (Florian Weimer)
- iconvdata: SHIFT_JISX0213 decoding lacks pending character reset (CVE-2026-77117) (Florian Weimer)
- localedata: bn_BD, bn_IN: use full Gregorian month names for abmon (Azharul Haque)
- manual: Fix some typos in the Low-Level Input/Output chapter (Collin Funk)
- x86: Update AVX10 support (H.J. Lu)
- Document CVE-2026-18374 and new CVSS tag (Siddhesh Poyarekar)
- aarch64: Add memory clobber to pkey_write (Yury Khrustalev)
- stdlib: Fix right-justification in strfmon (bug 34510, CVE-2026-19499) (Florian Weimer)
- hurd: Set _TIME_BITS=32 for installed programs on i386/Hurd (Samuel Thibault)
- Add check-symbol-version.awk (H.J. Lu)
- LoongArch: Add standard search paths for 32-bit (mengqinggang)
- LoongArch: Support pointer guard on LoongArch32 (mengqinggang)
- hurd: Warn about setting _TIME_BITS=64 on i386 GNU Hurd (Samuel Thibault)
- math: Update tanh from CORE-MATH (revision bb39e4fa) (Adhemerval Zanella)
- tests: elf: Fix flaky thp tests (Yury Khrustalev)
- Remove applied or redundant patches:
  - glibc-rh2457183-1.patch
  - glibc-rh2457183-2.patch

* Tue Sep 01 2026 Florian Weimer  <fweimer@redhat.com> - 2.44.9000-2
- Fail the build if there are unexpected test failures (#2449608)

* Tue Aug 25 2026 Frédéric Bérat <fberat@redhat.com> - 2.44.9000-1
- Auto-sync with upstream branch master,
  commit 53e5f02a6bca102884daed79abd1540aa9b9d19c:
- support: fix typo in support_readdir [BZ #34564] (Sam James)
- stdlib: Fix tst-stdbit-builtins.c build on clang-23 (Adhemerval Zanella)
- elf: Make string tunables startup-only (Adhemerval Zanella)
- posix: Remove unnecessary overflow check in wordexp (BZ 34090) (Adhemerval Zanella)
- Revert "tests: Remove target-specific huge-page size definition for THP-aware load segment alignment" (Adhemerval Zanella)
- powerpc: Fix preprocessor conditional in soft-float __longjmp (bug 34530) (Adhemerval Zanella)
- m68k: remove sysdeps/m68k/m680x0/fpu/w_fmod_compat.c (bug 34559) (Andreas Schwab)
- hurd: Make __pthread_timedblock update relative timeout on signal (Samuel Thibault)
- Makerules/Makeconfig: Add rtlddir-build for the libc.so loader reference (Tiago Dinis)
- tests: Remove target-specific huge-page size definition for THP-aware load segment alignment (Xi Ruoyao)
- string: Declare Issue 8 functions for POSIX.1-2024 [BZ #34466] (Matthias Goergens)
- nscd: replace echo with printf builtin in nscd init script (Ross Burton)
- string: vectorize strspn single-accept-char case (Matt Turner)
- string: simplify find_zero_ne_all (Matt Turner)
- string: add find_ne_all to string-fza.h (Matt Turner)
- elf: Remove __glibc_likely from _dl_sort_maps (litenglong)
- malloc: aarch64: Add ifuncs for malloc functions (Yury Khrustalev)
- malloc: Refactor malloc API into a separate header (Yury Khrustalev)
- stdio-common: Remove fallback realloc calls from vfscanf (Florian Weimer)
- stdio-common: Use reallocarray for wide strings in vfscanf (bug 34531) (Florian Weimer)
- time: Fix integer truncation in strftime (bug 34538) (Florian Weimer)
- powerpc: Fix non-atomic stack pointer update in fortified longjmp (bug 34530) (Florian Weimer)
- Arm: Remove inline assembler from string-fza.h (Wilco Dijkstra)
- benchtests: Increase iterations for strpbrk/strspn (Wilco Dijkstra)
- manual: Use string values for glibc.cpu.x86_shstk in tunables example (Arjun Shankar)
- stdlib: Remove cache from rpmatch (bug 34526) (Florian Weimer)
- resolv: Test case for accepting mismatching, corrupted packets (Florian Weimer)
- resolv: Fix __libc_res_queriesmatch buffer size argument in send_dg (bug 34346) (Florian Weimer)
- resolv: Handle ternary return value in __libc_res_queriesmatch (bug 34345) (Florian Weimer)
- support: Add resolv_response_set_buffer (Florian Weimer)
- misc: Fix out-of-bounds array write in tdelete (bug 34506) (Florian Weimer)
- m68k: Fix fmod/fmodf infinite recursion (BZ 34508) (Adhemerval Zanella)
- inet/arpa/inet.h: Fix typo in documentation of inet_ntop (jb2170)
- elf: build the IFUNC resolver stack protector tests only with ssp (Matt Turner)
- nscd: Define nscd_ssize_t as int32_t unconditionally (Magnus Lindholm)
- elf: Fix tst-nodelete-dlclose-dso.c on clang-23 (Adhemerval Zanella)
- gnulib: Fix tst-gcc.c build with clang-23 (Adhemerval Zanella)
- malloc: Fix malloc/tst-mallocfork3.c on clang-23 (Adhemerval Zanella)
- rt: Fix tst-aio{9,10}.c on clang-23 (Adhemerval Zanella)
- stdio-common: Fix tst-setvbuf2.c on clang-23 (Adhemerval Zanella)
- stdlib: Adapt tst-stdbit-builtins.c _BitInt tests on clang (Adhemerval Zanella)
- elf: Fix dl-cache.c build with clang-23 (Adhemerval Zanella)
- linux: align the ancillary buffer in tst-socket-timestamp (Matt Turner)
- elf: Fix clang-18 build of elf/tst-ifunc-fault-mod.c test (Adhemerval Zanella)
- elf: Fix tunconf.c build with clang (Adhemerval Zanella)
- aarch64: Use __glibc_likely macro in comment in dl-tlsdesc.S (Yury Khrustalev)
- aarch64: Standardize code by using macros __glibc_{un,}likely (caiyinyu)
- strace-tst-thp.sh: Allow unsupported THP tests (H.J. Lu)
- stdio-common: Restore while (1) loop in printf_positional (Florian Weimer)
- alpha: Use the generic gethostname (Magnus Lindholm)
- posix: Do not recurse once per pattern component in glob [BZ #34453] (Adhemerval Zanella)
- posix: Remove the alloca uses from glob_in_dir (Adhemerval Zanella)
- posix: Use malloc instead of alloca for the glob brace expansion (Adhemerval Zanella)
- posix: Use malloc instead of alloca for the glob user name (Adhemerval Zanella)
- posix: Move the glob home directory lookups out of __glob (Adhemerval Zanella)
- posix: Use malloc instead of alloca for the glob directory name (Adhemerval Zanella)
- LoongArch: Fix intermittent nptl/tst-cancel32 failure (mengqinggang)
- elf: Use the effective lazy mode for the deferred IRELATIVE pass (Adhemerval Zanella)
- elf: Honour skip_ifunc for cross-object IFUNC relocations [BZ #34428] (Adhemerval Zanella)
- elf: preserve exit code in tests (Sam James)
- nss: Use test resolver for tst-getaddrinfo4 (Adhemerval Zanella)
- sysdeps: Remove duplicated INTERNAL_SYSCALL_NCS macros (Ryota Saito)
- nss: Use reallocarray to prevent integer overflow in getaddrinfo (bug 33977) (Marcus Poller)
- string: Speed up strcasecmp test data initialization (Magnus Lindholm)
- string: Speed up strcmp test data initialization (Magnus Lindholm)
- arm: Order the rtld link after libgcc-stubs.a (Adhemerval Zanella)
- Makefile: Order the top-level stamp files before the subdirectory fan-out (Adhemerval Zanella)
- Makerules: Make the .dt to .d conversion safe against concurrent sub-makes (Adhemerval Zanella)
- Makefile: Only print the test summary in the second pass of 'make check' (Adhemerval Zanella)
- Makerules: Only install the ABI lib-names header from the top level (BZ 34439) (Rudi Heitbaum)
- Fix gen-as-const-headers races with the parallel subdir recursion (BZ 34438) (Adhemerval Zanella)
- alpha: expect test-float32x-float64-div to fail (Matt Turner)
- alpha: add the denormal trap enable bit to FE_NOMASK_ENV (Matt Turner)
- linux: Inline syscall cancellation to keep wrapper frames observable (BZ 34338) (Adhemerval Zanella)
- stdio-common: avoid repeated regexp matches in tst-printf-format.awk (Matt Turner)
- stdio-common: run AWK in the C locale in the printf format tests (Matt Turner)
- powerpc: Fix -mlong-double-128 IBM format configure test for Clang (Matt Turner)
- ldbl-opt: Fix -mlong-double-128 configure test for Clang (Matt Turner)
- elf: Improve diagnostics for static TLS exhaustion (Frédéric Bérat)
- hurd: Fix build after the ftw kernel_stat.h inclusion (Adhemerval Zanella)
- rt: skip nanosleep interval and abs test for low precision clocks (Mark Wielaard)
- alpha: Fix stack alignment in makecontext (Magnus Lindholm)
- io: fix ftw ABI on MIPS n64 (Xi Ruoyao)
- sysdeps: Fix comment typos in sysdeps/unix/sysdep.h (Ryota Saito)
- math: Fix x86_64 tanh _FloatN aliases binding to the FMA variant [BZ 34465] (Adhemerval Zanella)
- dlfcn: Deprecate dlinfo request type RTLD_DI_ORIGIN (bug #24298) (Arjun Shankar)
- benchtests: Create objdir in the bench-%.c generation rule (Adhemerval Zanella)
- misc: Makefile style fix (Yury Khrustalev)
- elf: test: handle different rootsbindir in tst-ldconfig-cache (Xi Ruoyao)
- localedata: Add brh_PK locale for Brahui language [BZ #33952] (Hammad Mengal)
- math: Fix sinh worst-case results for |x| > 36.736801 [BZ 34441] (Adhemerval Zanella)
- AArch64: Add ifunc masking tunable (Wilco Dijkstra)
- hurd: fix fork's longjmp demangling on i386 (Samuel Thibault)
- hurd: Make the readlink __fstatat64 references optional (Samuel Thibault)
- NEWS: add 2.45 section (Andreas K. Hüttel)
- version.h: bump to 2.44.9000 / development (Andreas K. Hüttel)

* Wed Aug 12 2026 Sun Haiyong <sunhaiyong@zdbr.net> - 2.44-2
- Add the glibc_has_lib{anl,nsl,util} macro to indicate whether the lib{anl,nsl,util} library is available.

* Tue Aug 04 2026 Frédéric Bérat <fberat@redhat.com> - 2.44-1
- Auto-sync with upstream branch release/2.44/master,
  commit 9bcb85688e58847191deb42bfc68d60802078df4:
- io: fix ftw ABI on MIPS n64 (Xi Ruoyao)
- math: Fix x86_64 tanh _FloatN aliases binding to the FMA variant [BZ 34465] (Adhemerval Zanella)
- math: Fix sinh worst-case results for |x| > 36.736801 [BZ 34441] (Adhemerval Zanella)
- hurd: fix fork's longjmp demangling on i386 (Samuel Thibault)
- hurd: Make the readlink __fstatat64 references optional (Samuel Thibault)
- NEWS: start 2.44.1 section (Andreas K. Hüttel)
- advisories: replace with ADVISORIES text file (Andreas K. Hüttel)
- ChangeLog.old/ChangeLog.33: add (Andreas K. Hüttel)
- version.h, include/features.h: Increase version number (Andreas K. Hüttel)
- NEWS: drop empty section (Andreas K. Hüttel)
- po: update (only line number changes) (Andreas K. Hüttel)
- libc.pot: regenerate (Andreas K. Hüttel)
- hurd: Make setitimer clear interval on value being 0 (Samuel Thibault)
- hurd: xfail more tests waiting for barrier setpshared support (Samuel Thibault)
- manual/install.texi, INSTALL: update version numbers (Andreas K. Hüttel)
- resolv: Disable TCP servers in tst-resolv-res_init-failure (Florian Weimer)
- NEWS: mention more recent developments (Andreas K. Hüttel)
- math: test: Fix unsupported check in test-narrowing-trap (Yury Khrustalev)

* Tue Jul 21 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-25
- Auto-sync with upstream branch master,
  commit a5aa0df24ad61a7dbc0f7c0dc9da7387ec0e974d:
- hurd: demangle pointers on fork's longjmp (Samuel Thibault)
- hurd: Add __readlink and readlink to dl-sysdep.c (Samuel Thibault)
- hurd: Add __fstatat64 to dl-sysdep.c (Samuel Thibault)
- manual: Add stability warning regarding system-wide tunables (Florian Weimer)
- contrib.texi: update (Andreas K. Hüttel)
- NEWS: insert list of fixed bugs (Andreas K. Hüttel)
- NEWS: editorial changes (Andreas K. Hüttel)
- math: Update tanh from CORE-MATH (revision cf237fa0) (Adhemerval Zanella)
- Revert "malloc: Remove dynamic mmap/trim threshold [BZ #30769]" (Peter Bergner)
- Add RWF_NOSIGNAL from Linux 6.18 to bits/uio-ext.h (Adhemerval Zanella)
- math: Fix inaccurate sin/cos/tan for large arguments (BZ 34376) (Adhemerval Zanella)
- benchtests: Add path-oriented workloads to tan (Adhemerval Zanella)
- benchtests: Add path-oriented workloads to sin (Adhemerval Zanella)
- benchtests: Add path-oriented workloads to cos (Adhemerval Zanella)
- sparc: Align THP tests to the 8MB huge-page size (Adhemerval Zanella)
- elf: Defer arch PLT IFUNC relocations in the two-phase relocation split (Adhemerval Zanella)
- sparc: Fix static IFUNC startup crash by redirecting __mempcpy (BZ #34396) (Adhemerval Zanella)
- Revert "strace-tst-thp.sh: Allow unsupported THP tests" (H.J. Lu)
- strace-tst-thp.sh: Allow unsupported THP tests (H.J. Lu)
- thp: Disable THP if THP isn't supported by kernel (H.J. Lu)
- thp: Link THP PDE tests with $(LOAD-THP-ADDRESS-LDFLAGS) (H.J. Lu)
- Add advisory text for CVE-2026-6368 (Adhemerval Zanella)
- posix: Fix wordexp WRDE_APPEND to preserve state on non-NOSPACE errors (BZ 34090, CVE-2026-6368) (Adhemerval Zanella)
- ldconfig: add --install option (DJ Delorie)
- po: Integrate translations (Andreas K. Hüttel)
- s390: Use 64bit branch relative on count instruction in strncpy-z900.S [BZ #34398] (Stefan Liebler)
- Use correct type for glibc.malloc.perturb in tst-tunconf1.c (Stefan Liebler)
- benchtests: Build benchmarks in parallel (Adhemerval Zanella)
- sparc: Fix static (non-PIE) executables when PIE is enabled by default (Adhemerval Zanella)
- elf: Remove unused tunable_seclevel_t (Adhemerval Zanella)
- elf: Remove _dl_unload_cache (Adhemerval Zanella)
- manual: Document default AT_SECURE handling for system-wide tunables (Adhemerval Zanella)
- elf: Let environment aliases override overridable system-wide tunables (Adhemerval Zanella)
- elf: Avoid redundant ld.so.cache reload after first load (Adhemerval Zanella)
- elf: Verify the tunable cache header signature and version (Adhemerval Zanella)
- elf: Bound the tunable cache string table against the mapping size (Adhemerval Zanella)
- localedata: Use libc-alpha ML as the canonical contact (Siddhesh Poyarekar)
- posix: Use unique PID file in tst-spawn3 and tst-spawn3-pidfd (Florian Weimer)
- localedata: Avoid concurrently written locales in gen-locale.sh (Florian Weimer)
- Add system-wide tunables: implement overridability (DJ Delorie)

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.43.9000-24
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Tue Jul 07 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-23
- Auto-sync with upstream branch master,
  commit b5eecf35d91a3b29cff80b731bbc6bcce6863827:
- libc.pot: regenerate (Andreas K. Hüttel)
- Revert "malloc: aarch64: Add ifuncs for malloc functions" (Yury Khrustalev)
- netinet/tcp.h: Sync with Linux 6.15 and fix struct tcp_info tail (BZ 34347) (Adhemerval Zanella)
- Add OPEN_TREE_NAMESPACE and FSMOUNT_NAMESPACE to sys/mount.h (Adhemerval Zanella)
- s390: Prevent hoisting the thread-pointer read in THREAD_SET_STACK_GUARD (BZ 34297) (Adhemerval Zanella)
- Add new AArch64 HWCAP definitions from Linux 6.14, 6.18 and 7.0 to bits/hwcap.h (Adhemerval Zanella)
- Makefile: Depend on elf/subdir_lib only if $(subdirs) has elf (H.J. Lu)
- sysdeps/x86: don't spuriously mark tests as xfail (Andreas Schwab)
- riscv: Add RVV strncpy for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV stpncpy for both multiarch and non-multiarch builds (Yao Zihong)
- Add tst-thp-size-mod.so dependency to strace THP tests (H.J. Lu)
- build-many-glibcs.py: Update Linux kernel version to 7.1 (Adhemerval Zanella)
- Update kernel version to 7.1 in header constant tests (Adhemerval Zanella)
- Update syscall lists for Linux 7.1 (Adhemerval Zanella)
- Add NT_RISCV_USER_CFI from Linux 7.0 to elf.h (Adhemerval Zanella)
- Add IPPROTO_AGGFRAG from Linux 6.14 to netinet/in.h (BZ 34347) (Adhemerval Zanella)
- Add SCHED_GETATTR_FLAG_DL_DYNAMIC from Linux 7.1 to bits/sched.h (Adhemerval Zanella)
- Update PIDFD_* constants for Linux 7.1 (Adhemerval Zanella)
- Add new LoongArch HWCAP definitions from Linux 7.0 and 7.1 to bits/hwcap.h (Adhemerval Zanella)
- Add new constants from Linux 6.12, 6.18 and 6.19 to bits/fcntl-linux.h (Adhemerval Zanella)
- x86: Remove unused VZEROUPPER_SHORT_RETURN macro from memset (RyotaSaito)
- string: Fix memory leak in argz-addsep.c (Samuel Balazi)
- Makerules: run test-container helper through the built loader (Adhemerval Zanella)
- Makerules: add 'make check-parallel' to run tests without serialization (Adhemerval Zanella)
- Run check-installed-headers concurrently for each header (Adhemerval Zanella)
- Makefile: Do not install the container testroot if not running tests (Adhemerval Zanella)
- Makefile: Do not force elf last for the others and tests passes (Adhemerval Zanella)
- Makefile: Run the subdirectory recursion in parallel (Adhemerval Zanella)
- scripts/gen-sorted.awk: Also emit the subdirectory dependency edges (Adhemerval Zanella)
- intl: create correct directory in tst-translit.sh (Sam James)
- po/*.po: integrate current state of translations (Andreas K. Hüttel)
- po/libc.pot: regenerate (Andreas K. Hüttel)
- Add system-wide tunables: manual (DJ Delorie)
- Add system-wide tunables: Filters (DJ Delorie)
- Add system-wide tunables: Apply tunables part (DJ Delorie)
- Add system-wide tunables: cache ld.so.cache (DJ Delorie)
- Add system-wide tunables: ldconfig part (DJ Delorie)
- malloc: Don't call __get_thp_mode/__get_thp_size twice (H.J. Lu)
- nis: Fix a memory leak in nis_creategroup when malloc fails (Jiri Stransky)
- stdio-common: Fix scanf nan/inf pushback [BZ #34208] (Xiang Gao)
- nss: Remove --enable-static-nss configure option (Michael Ford)
- manual: Document indirect functions (IFUNC) (Adhemerval Zanella)
- ppc64le: Restore optimized memchr for power10 [BZ #34300] (Sachin Monga)
- riscv: Fix RV32 libthread_db THREAD_SELF register layout (Shengwen Cheng)
- elf: Fix clang-18 build of ifunc resolver tests (Adhemerval Zanella)
- arm: Xfail 2 static THP tests (H.J. Lu)
- thp: Limit THP code padding to 2 * THP page size (H.J. Lu)
- Update documentation of iconv [BZ #30136] (Mike FABIAN)
- AArch64: additional mathvec build system cleanups. (Pierre Blanchard)
- AArch64: Update SHARED-FILES with files from Arm Optimized-Routines (Pierre Blanchard)
- AArch64: Update mathvec directory structure. (Pierre Blanchard)
- hppa: Fix missing call to __feraiseexcept (BZ 34306) (John David Anglin)

* Tue Jun 23 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-22
- Auto-sync with upstream branch master,
  commit b61b98e3d0c81c85200e2082407708c7b0e821a3:
- resolv: Add test for gethostbyname_r unaligned buffer [BZ #18287] (Sergey Kolosov)
- Define _PATH_MOUNTED as "/etc/mtab" (Justus Winter)
- Add advisory text for CVE-2026-6791 (Adhemerval Zanella)
- posix: Fix stack overflow in wordexp tilde expansion (BZ 34091, CVE-2026-6791) (Adhemerval Zanella)
- riscv: Add RVV memmove for both multiarch and non-multiarch builds (Yao Zihong)
- elf: Support THP segment load with madvise enabled THP (H.J. Lu)
- advisories: Update GLIBC-SA-2026-0012 metadata (Carlos O'Donell)
- Remove unused THREAD_SET_POINTER_GUARD and THREAD_COPY_POINTER_GUARD (Adhemerval Zanella)
- resolv: Add test case tst-ns_sprintrr (bug 34033, bug 34069) (Florian Weimer)
- resolv: Fix buffer overreads in ns_sprintrrf (CVE-2026-6238) (Florian Weimer)
- resolv: More types as unknown in ns_sprintrrf (CVE-2026-5435) (Florian Weimer)
- resolv: Check for inet_ntop failure in ns_sprintrrf (Florian Weimer)
- resolv: Improve formatting of unknown records in ns_sprintrrf (Florian Weimer)
- resolv: Fix ns_sprintrrf formatting of class, type values (bug 34289) (Florian Weimer)
- resolv: Declare __p_class_syms, __p_type_syms for internal use (Florian Weimer)
- Update GLIBC-SA-2026-0012 to mention A6 records (Florian Weimer)
- string: Improve memchr random test (Wilco Dijkstra)
- AArch64: Vectorise SVE fp64 sin/cos special case (Dylan Fleming)
- AArch64: Vectorise AdvSIMD fp64 sin/cos special case (Dylan Fleming)
- AArch64: Vectorise SVE fp32 sin/cos special case (Dylan Fleming)
- AArch64: Vectorise AdvSIMD fp32 sin/cos special case (Dylan Fleming)
- news: Describe AArch64-specific changes for 2.44 (Yury Khrustalev)
- elf: Do not scrub AT_RANDOM to a constant when reseeding fails (BZ 34197) (Adhemerval Zanella)
- manual: Update memchr description [BZ #19406] (Wilco Dijkstra)
- hurd: Add ETH_TLEN and ETH_FCS_LEN (Samuel Thibault)
- hurd: Fix ETH_P_PUP (Samuel Thibault)
- Factorize if_arp.h (Samuel Thibault)
- elf: Scrub and reseed the AT_RANDOM bytes after deriving the guards (BZ 34197) (Adhemerval Zanella)
- Consolidate dl-osinfo.h into the generic implementation (Adhemerval Zanella)
- Consolidate the C pointer guard and align the assembly implementations (Adhemerval Zanella)
- Remove the jmp_buf stack pointer demangle on ABIs that do not mangle it (Adhemerval Zanella)
- Split pointer_guard.h into C and assembly headers (Adhemerval Zanella)
- Enable the pointer guard in the dynamic loader (Adhemerval Zanella)
- Consolidate pointer guard to use a relro variable instead of the TCB (Adhemerval Zanella)
- elf: Propagate the pointer guard to ld.so loaded via static dlopen (BZ 34196) (Adhemerval Zanella)
- Remove applied or redundant patches:
  - glibc-RHEL-172425-1.patch
  - glibc-RHEL-172425-2.patch
  - glibc-RHEL-172425-3.patch
  - glibc-RHEL-172425-4.patch
  - glibc-RHEL-172425-5.patch

* Tue Jun 16 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-21
- Auto-sync with upstream branch master,
  commit a767fbcff0eefc64cb6b2369a34b5205468dbafd:
- math: Sync acosh with CORE-MATH 887cab6f (Adhemerval Zanella)
- inet: Remove unused STATIC_NSS define (Michael Ford)
- nss: Remove <gnu/lib-names.h> include from nsswitch.c (Michael Ford)
- arm: Save/restore VFP registers in PLT trampolines (BZ 34144, BZ 15792) (Adhemerval Zanella)
- aarch64: Fix static PIE CPU feature detection (BZ 34205) (Adhemerval Zanella)
- nptl: open threads comm with O_WRONLY|O_CLOEXEC (Sana Kazi)
- malloc: aarch64: Add ifuncs for malloc functions (Yury Khrustalev)
- rtld: cache cpuid results on the stack for intel (Fabian Rast)
- Fix -Wconstant-logical-operand error for Hurd (Joseph Myers)
- Fix -Werror=constant-logical-operand errors in soft-fp (Joseph Myers)
- Fix -Wconstant-logical-operand error in tst-printf-format-skeleton.c (Joseph Myers)

* Wed Jun 10 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-20
- Auto-sync with upstream branch master,
  commit 9cf4dd03bdfd8b4113400e6b56c6d665c3c739ae:
- riscv: Keep __memcmpeq alias with RVV memcmp (Zihong Yao)
- fcntl-linux.h : Fix typo in comments. (bug 17119) (Brian Jorgensen)
- iconv: Suppress intermediate errors with //TRANSLIT (bug 34236) (Florian Weimer)
- nscd: Typo in comment (Josef Johansson)
- libio: use _IO_have_wbackup for wide streams (Andreas Schwab)
- elf: don't clobber ld.so.conf in tst-glibc-hwcaps-prepend-cache [BZ #34210] (Sam James)
- elf: Remove inhibit_stack_protector from __ifunc_resolver (Adhemerval Zanella)
- elf: Set up TLS slotinfo for dlopen'd modules before relocation (BZ 34170) (Adhemerval Zanella)
- malloc: Simplify _int_free_chunk (Wilco Dijkstra)
- riscv: Add RVV strrchr for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV strchr for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV memchr for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV memccpy for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV memcmp for both multiarch and non-multiarch builds (Yao Zihong)
- malloc: Reduce maximum arenas (Wilco Dijkstra)
- resolv: reset _u._ext.nscount in __res_iclose [BZ #34154] (Adam Yi)
- sysdeps/ieee754/ldbl-128ibm-compat/test-printf-chk-ldbl-compat.c: Fix typo (Alejandro Colomar)
- malloc: Improve documentation of malloc tunables (Wilco Dijkstra)
- malloc: Minor cleanups (Wilco Dijkstra)
- support: Also run malloc hugetlb=1 tests when transparent hugepage is 'always' (Adhemerval Zanella)
- arm: Fix main-in-dso with non-BFD linkers (BZ 34098) (Adhemerval Zanella)
- elf: Fix tst-ifunc-tls-init with --disable-default-pie (Adhemerval Zanella)
- powerpc64le: Add optimized __memcmpeq for POWER10 (Sachin Monga)

* Tue Jun 02 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-19
- Auto-sync with upstream branch master,
  commit c5278a64282f1c1f9a88711bac7b4e1469f851d6:
- arm: Redirect memcpy to __memcpy_arm for loader/static init code (Adhemerval Zanella)
- misc: Fix typos in comments (Yury Khrustalev)
- hurd: define SO_TIMESTAMP in socket.h (Diego Nieto Cid)
- malloc: aarch64: Remove broken memory tagging (Yury Khrustalev)
- hesiod: use booleans in parser macro calls (Adhemerval Zanella)
- hesiod: fix swapped arguments in service parser (Adhemerval Zanella)
- math: Fix non-narrowing test build with arg-format conditions (Adhemerval Zanella)
- aarch64: Use build attributes for asm feature marking (Muhammad Kamran)
- misc: add a new test for gethostname (Martin Coufal)
- test: Fix and stabilize tst-wcsmbs-clone-overflow test (Frédéric Bérat)
- math: Fix fma alignment when exponent difference is exactly 64 (BZ 34183) (Adhemerval Zanella)

* Thu May 28 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-18
- Auto-sync with upstream branch master,
  commit b20b94006c79d65d75e5bd3a8d14fbcf9cd5bee6:
- support: Skip malloc hugetlb={1,2} variants when kernel cannot honor them (Adhemerval Zanella)
- elf: Re-initialise static TLS after .tdata relocation (BZ 34164) (Adhemerval Zanella)
- Arch64: Add support for SVE2 ifuncs (Wilco Dijkstra)
- hurd: adjtime: on error return -1 and set errno (Diego Nieto Cid)
- sunrpc/Makefile: Split and sort tests (Avinal Kumar)
- Hurd: restore some SIOC ioctls (Samuel Thibault)
- Hurd: comment ioctls which cannot currently compile (Samuel Thibault)
- Hurd: comment PF_ROUTE/AF_ROUTE defines (Samuel Thibault)
- Hurd: comment PF_LINK/AF_LINK defines (Pino Toscano)
- s390: Enabling lint-makefiles (Stefan Liebler)

* Tue May 26 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-17
- Auto-sync with upstream branch master,
  commit f531cab5891cc71442dcced4abe8ecc6ef15e61f:
- hurd: let the root user raise its priority (Diego Nieto Cid)
- hurd: add validations in msync (Etienne Brateau)
- hurd: clamp the setpriority prio argument to the range [-NZERO, NZERO-1] (Diego Nieto Cid)
- intl: Fix tst-gettext under inherited LC_* environment (Adhemerval Zanella)
- nptl: Skip tst-pthread-gdb-attach{, -static} on env mismatches (Adhemerval Zanella)
- alpha: fix setrlimit compat symbol for negative rlim values besides -1 (Matt Turner)
- sh: reload r3 after arg evaluation in INTERNAL_SYSCALL [BZ #34167] (Matt Turner)
- elf: Initialize TCB and stack-protector before static IFUNC resolvers (BZ 20680, BZ 27582, BZ 28817) (Adhemerval Zanella)
- elf: Initialize static TLS before relocation processing (BZ 34164) (Adhemerval Zanella)
- x86: Revert "x86: Lower non-temporal copy threshold for Hygon" (Adhemerval Zanella)
- string: Improve test-memchr page cross checks (Wilco Dijkstra)
- Vectorise special cases for SVE log1p(f) (Thomas Daubney)
- stdio-common: Optimize scanf %ms series array expansion (Rocket Ma)
- Vectorise special cases for SVE inverse hyperbolics (Thomas Daubney)
- x86: Fix non-temporal memset unreachable on AMD Zen 3/4/5 (zombie12138)
- libio: Ignore doallocate for open_memstream and open_wmemstream [BZ #34019] (Xiang Gao)
- libio: Ignore setbuf for open_memstream and open_wmemstream [BZ #34019] (Xiang Gao)
- x86: Lower non-temporal copy threshold for Hygon (xiejiamei)
- elf: Don't crash in dlsym when tail-called from a constructor [BZ #34156] (Daan De Meyer)
- SHARED-FILES: Update gettext sync record (Avinal Kumar)
- intl: Fix undefined pointer behaviour (Avinal Kumar)
- Fix hurd bootstrap after 4c6f92daead (Adhemerval Zanella)
- elf: Use dl_scratch_buffer for LD_LIBRARY_PATH copy in _dl_init_paths (Adhemerval Zanella)
- elf: Use dl_scratch_buffer for DST expansion in _dl_map_object_deps (Adhemerval Zanella)
- elf: Replace alloca with dl_scratch_buffer in _dl_load_cache_lookup (Adhemerval Zanella)
- elf: Replace alloca/VLA with dl_scratch_buffer in dl-load.c (Adhemerval Zanella)
- support: Add use_stack_min option to support_small_thread_stack_size (Adhemerval Zanella)
- elf: Add dl_scratch_buffer, a loader-side scratch buffer (Adhemerval Zanella)
- malloc: Small fix for code readability (Yury Khrustalev)
- s390: Adjust configure check for static-pie support. (Stefan Liebler)
- nss_files: use booleans in parser macro calls (Andreas Schwab)
- nss_files: fix swapped arguments in service parser (Andreas Schwab)

* Tue May 19 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-16
- Auto-sync with upstream branch master,
  commit dee4e2446f09ab2f2d125f5021b93e22c50fa6e5:
- Regenerate 'configure' (Paul Eggert)
- AArch64: Optimize memcmp for Kunpeng 950 with SVE (Weihong Ye)
- Simplify tzdb-related configuration (Paul Eggert)
- timezone: sync to tzdb 2026b (Paul Eggert)
- x86: Lower non-temporal copy threshold for Hygon (xiejiamei)
- libio: Fix fmemopen_write on appending mode (BZ 34006) (Rocket Ma)
- elf: Defer all IRELATIVE relocations until after PLT setup (Adhemerval Zanella)
- malloc: Remove dynamic mmap/trim threshold [BZ #30769] (Wilco Dijkstra)
- intl: Fix memory leak in _nl_find_domain on allocation failure (Avinal Kumar)
- intl: Remove pre-C99 fallbacks from plural-exp.c (Avinal Kumar)
- intl: Remove PRI_MACROS_BROKEN from loadmsgcat.c (Avinal Kumar)
- intl: Remove IN_LIBGLOCALE dead code (Avinal Kumar)
- AArch64: simplify __libc_arm_za_disable failure path (Muhammad Kamran)
- stdio-common: Silence clang -Wfortify-source warning in tst-vfscanf-bz34008 (Adhemerval Zanella)
- elf: Batch program-header reads in _dl_map_segments (oversight fix) (Adhemerval Zanella)
- elf: Fix 785a028ab70 for PTHREAD_STACK_MIN platforms (Adhemerval Zanella)
- elf: Fix elf/tst-bz26577-minstack.c on hurd (Adhemerval Zanella)
- libio: Fix race in _IO_new_file_init_internal initialization order [BZ #33785] (Shamil Abdulaev)
- test: Add gconv refcount leak test for swscanf (Frédéric Bérat)
- libio: Fix gconv module reference counter overflow in swscanf (Frédéric Bérat)
- elf: Eliminate alloca for program-header table in the ELF loader (Adhemerval Zanella)
- elf: Fix stack overflow in _dl_map_object_from_fd with large e_phnum (BZ 26577) (Adhemerval Zanella)
- intl: Add tests for plural expression hardening (Avinal Kumar)
- intl: Import plural expression hardening from GNU gettext (Avinal Kumar)
- arm: Enable static-pie support (BZ 34098) (Adhemerval Zanella)

* Mon May 11 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-15
- Auto-sync with upstream branch master,
  commit b28ffb926f34934a19c5e853504bdc8a8d57137f:
- riscv: redirect strlen in early startup (Andreas Schwab)
- resolv, rt: Change some extern inline functions to static inline (Peter Collingbourne)
- riscv: Add RVV strncmp for both multiarch and non-multiarch builds (Yao Zihong)
- riscv: Add RVV strcmp for both multiarch and non-multiarch builds (Yao Zihong)
- support: add support_ptr_after_free (Yury Khrustalev)
- stdio-common: Fix buffer overflow in scanf %mc [BZ #34008] (Rocket Ma)
- i386: Replace inline asm rotates in pointer_guard with stdc_rotate_{left,right} (Uros Bizjak)
- x86_64: Replace inline asm rotates in pointer_guard with stdc_rotate_{left,right} (Uros Bizjak)
- stdlib: Add internal stdc_rotate_left implementation (Uros Bizjak)
- Drop "(C) YYYY" from DCO'd contributions. (Carlos O'Donell)
- libio: Fix ungetwc operating on byte stream [BZ #33998] (Rocket Ma)
- stdlib: add missing stdc_rotate_right_ull alias when builtin is available (Uros Bizjak)
- stdbit: Fix builtin name used in __glibc_has_builtin check for rotate_right (Uros Bizjak)
- misc: fix lint-makefiles failures (Yury Khrustalev)
- riscv: Add RVV strlen for both multiarch and non-multiarch builds (Yao Zihong)
- support: Improve tst-support_descriptors compatibility with containers (Florian Weimer)
- localedata: update LC_ADDRESS and LC_NAME for ko_KR (Jiho Lee)
- Use Linux 7.0, MPC 1.4.1 in build-many-glibcs.py (Joseph Myers)
- x86: Enable Prefer_No_AVX512 for Hygon model 0x8 (xiejiamei)
- stdio-common: Fix overflow registering modifier [BZ #34086] (Rocket Ma)
- Return different exit codes when gai_result is > -100 (Petr Menšík)
- nss: Add verbose flag to getent tool (Petr Menšík)
- hugepages: close fd on error path in __get_thp_mode (Shamil Abdulaev)
- Update link in SECURITY.md. (Collin Funk)
- locale: memory leak in newlocale [BZ #25770] (Dmitry Kovalenko)
- README: fix stale bug-reporting URL [BZ #34094] (Shamil Abdulaev)
- manual: clarify _FILE_OFFSET_BITS Y2038 implications [BZ #34095] (Shamil Abdulaev)
- misc: Optimize getusershell.c (Rocket Ma)
- Remove applied or redundant patches:
  - glibc-RHEL-172420.patch
  - glibc-RHEL-172421.patch

* Thu Apr 30 2026 Florian Weimer  <fweimer@redhat.com> - 2.43.9000-14
- Add downstream patches with fixes for vulnerabilities.
- Fix buffer overflow in scanf %%mc (CVE-2026-5450)
- Fix ns_sprintrrf buffer overreads (CVE-2026-6238)
- Fix ns_sprintrrf buffer overflow in TSIG record processing (CVE-2026-5435)
- Fix memory corruption in ungetwc (CVE-2026-5928)

* Tue Apr 28 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-13
- Auto-sync with upstream branch master,
  commit 40a42fc187c50312b333b6c36da622169affb71b:
- advisories: Update GLIBC-SA-2026-0012 metadata (Carlos O'Donell)
- advisories: Update GLIBC-SA-2026-0012 (Carlos O'Donell)
- Add advisory text for CVE-2026-5435 (Carlos O'Donell)
- Remove EXIT_UNSUPPORTED in stdlib/test-bz22786 if path is NULL (Stefan Liebler)
- Document CVE-2026-6238 (Siddhesh Poyarekar)
- tests: misc: Use new tunable handling for BTI and GCS tests (Yury Khrustalev)
- tests: time: Use new tunable handling (Yury Khrustalev)
- tests: nptl: Remove unused code from makefile (Yury Khrustalev)
- tests: nptl: Use new tunable handling (Yury Khrustalev)
- tests: misc: Use new tunable handling (Yury Khrustalev)
- tests: gmon: Use new tunable handling (Yury Khrustalev)
- tests: elf: Use new tunable handling (Yury Khrustalev)
- tests: Allow tests to append tunables (Yury Khrustalev)
- posix: fix false regex match with backrefs and $ anchor (Collin Funk)
- riscv: Remove duplicte memcpy redirect (Peter Bergner)
- riscv: Add RVV memcpy for both multiarch and non-multiarch builds (Yao Zihong)

* Wed Apr 22 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-12
- Adapted #2457183 patches to new sync.
- Auto-sync with upstream branch master,
  commit d4c66edeef6ced8fd15af0b3bfdadfb80501e96e:
- support: add support_address_diff function
- advisories: Reject GLIBC-SA-2026-0008
- advisories: Document rejection process in README.
- riscv: Add RVV strcpy for both multiarch and non-multiarch builds
- s390: Remove Wno-CFLAGS for rtld.c/dl-load.c/dl-reloc.c
- advisories: Fix spelling mistake in GLIBC-SA-2026-0009.
- Add advisory text for CVE-2026-5450
- Document CVE-2026-5358 and CVE-2026-5928
- AArch64: Implement AdvSIMD and SVE powr(f) routines
- benchtests: add libmvec powr inputs
- benchtests: add libmvec powrf inputs
- AArch64: Improve AdvSIMD and SVE pow(f).
- io: Consolidate ftw implementation
- io: Consolidate fts implementation
- riscv: Add RVV strcat for both multiarch and non-multiarch builds
- CONTRIBUTED-BY: Adjustments regarding s390-32, s390-64
- s390: Move files out of s390-64 folders
- s390: Switch to common-code headers
- s390: Remove s390-32 specific code in non s390-32 specific files
- s390: Remove support for s390-32.
- elf: Add test for THP alignment of large load segments
- Fix 'cbaud_to_speed' defined but not used on LA32
- localedata: Consistently use one space after 'category'
- localedata: Add Hunsrickisch locale for Brazil (hrx_BR)
- locale: Define Hunsrik (hrx) in iso-639.def
- advisories: Update GLIBC-SA-2026-0007.
- ga_IE: Add DCO header.
- Use pending character state in IBM1390, IBM1399 character sets (CVE-2026-4046)
- loongarch: Enable THP-aligned load segments by default on 64-bit
- elf: Align large load segments to PMD huge page size for THP
- tunables: Add glibc.elf.thp tunable for THP-aware segment alignment
- elf: Introduce _dl_map_segment_align hook for segment alignment tuning
- elf: Remove redundant _dl_map_segments declaration from dl-load.h
- mach: Fix tst-default-domain link
- elf: Remove _dl_process_pt_note
- hurd: __adjtime() to support NULL delta whilst returning olddelta.
- hurd: __adjtime(): struct timeval and time_value_t are not identical.
- hurd: Make adjtime reject out-of-range tv_usec values
- malloc: Remove unused aliases for malloc symbols
- hurd: Fix looking up /dev/tty/ (BZ 34070)
- localedata: Consistently use one space after 'category'
- Fix Irish date format.
- nss: fix __get_default_domain logic
- abilist.awk: Handle weak unversioned defined symbols
- sysdeps/unix/sysv/linux: Sort and put one test per line

* Wed Apr 15 2026 Adam Williamson <awilliam@redhat.com> - 2.43.9000-11
- Fix tmt tests to use dnf commands, not yum

* Mon Apr 13 2026 Florian Weimer  <fweimer@redhat.com> - 2.43.9000-10
- Switch back to old fts implementation (#2457183)

* Mon Apr 13 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-9
- Auto-sync with upstream branch master,
  commit dfb150f3aadd93118a78ef9e19c2663f0e1994b7:
- math: Add fast-path to fma (Adhemerval Zanella)
- posix: Add POSIX aliases to some spawn functions (Lucas Chollet)
- manual: update recent malloc tunable defaults (Rocket Ma)
- libio: Fix wide stream backup buffer leak on fclose [BZ #33999] (Xiang Gao)
- hugepages: Move THP helpers to generic hugepages abstraction (WANG Rui)
- resolv: Run tst-getaddrinfo-eai-again in a network namespace (Florian Weimer)

* Tue Apr 07 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-8
- Auto-sync with upstream branch master,
  commit 4ffc76bb0eba8a46a45a1a98811d769d0ca8627a:
- htl: Fix SEM_FAILED type (Samuel Thibault)
- io: Use gnulib fts implementation (BZ 22944, BZ 20331) (Adhemerval Zanella)
- stdlib: Add internal stdc_rotate_right implementation (Adhemerval Zanella)
- AArch64: Remove unused MIDR entries (Wilco Dijkstra)
- AArch64: Remove eMAG memset ifunc (Wilco Dijkstra)
- AArch64: Remove eMAG memchr ifunc (Wilco Dijkstra)
- hurd: Interrupted RPC returning EINTR when server has actually changed state. (Mike Kelly)
- hurd: alterations to MSG_EXAMINE interface (intr-msg.h) (Mike Kelly)
- malloc: Show hugetlb tunable default in --list-tunables (Wilco Dijkstra)
- io: ftw: Use state stack instead of recursion (BZ 33882) (Adhemerval Zanella)
- math: Sync sinh from CORE-MATH (Adhemerval Zanella)
- testsuite: fix test-narrowing-trap failure on platforms where FE_INVALID is not defined (Xi Ruoyao)
- Document CVE-2026-4046 (Siddhesh Poyarekar)
- x86_64: Prefer EVEX512 code-path on AMD Zen5 CPUs (Sajan Karumanchi)

* Mon Mar 30 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-7
- Auto-sync with upstream branch master,
  commit 6abe432ec4aa1456151be8f9567c4d68f41d68f7:
- math: Fix lgammaf regression on i686 (Adhemerval Zanella)
- math: Use polydd_cosh instead of polydd on cosh (Adhemerval Zanella)
- localedata: Add disclaimer to files contributed with assignment (Carlos O'Donell)
- advisories: Update GLIBC-SA-2026-0005 and GLIBC-SA-2026-0006. (Carlos O'Donell)
- resolv: Check hostname for validity (CVE-2026-4438) (Carlos O'Donell)
- Use #!/usr/bin/python3 in remaining Python scripts (Florian Weimer)
- LoongArch: Add new files for LA32 in sysdeps/unix/sysv/linux/loongarch/ilp32 (mengqinggang)
- LoongArch: Add support for LA32 in sysdeps/unix/sysv/linux/loongarch (mengqinggang)
- LoongArch: Add new file for LA32 in sysdeps/loongarch/ilp32 (mengqinggang)
- LoongArch: Add support for LA32 in sysdeps/loongarch/fpu (mengqinggang)
- LoongArch: Add support for LA32 in sysdeps/loongarch (mengqinggang)
- LoongArch: fix missing trap for enabled exceptions on narrowing operation (Xi Ruoyao)
- nptl: Fix nptl/tst-cancel31 fail sometimes (mengqinggang)
- resolv: Count records correctly (CVE-2026-4437) (Carlos O'Donell)
- Add advisory text for CVE-2026-4438 (Carlos O'Donell)
- Add advisory text for CVE-2026-4437 (Carlos O'Donell)
- Use binutils 2.46, MPC 1.4.0 in build-many-glibcs.py (Joseph Myers)

* Mon Mar 23 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-6
- Auto-sync with upstream branch master,
  commit cd013efb933680917c418f19c95b37d6838cd6fb:
- LoongArch: feclearexcept: skip clearing CAUSE (Xi Ruoyao)
- riscv: Resolve calls to memcpy using memcpy-generic in early startup (Adhemerval Zanella Netto)
- riscv: Treat clang separately in RVV compiler checks (Zihong Yao)
- math: Fix spurious overflow and missing errno for lgammaf (Adhemerval Zanella)
- misc: Fix a few typos in comments (Yury Khrustalev)
- math: Sync lgammaf with CORE-MATH (Adhemerval Zanella)
- math: Sync tgammaf with CORE-MATH (Adhemerval Zanella)
- Makefile: add allow-list for failures (Martin Coufal)
- string: Add fallback implementation for ctz/clz (Adhemerval Zanella)
- AArch64: Remove prefer_sve_ifuncs (Wilco Dijkstra)
- This reverts commit 6e8f32d39a57aa1f31bf15375810aab79a0f5f4b. (Dev Jain)
- elf: factor out ld.conf parsing (DJ Delorie)
- x86: Fix tanh ifunc selection (Adhemerval Zanella)
- x86_64: Add cosh with FMA (Adhemerval Zanella)
- math: Consolidated common definition/data for cosh/sinh/tanh (Adhemerval Zanella)
- math: Use tanh from CORE-MATH (Adhemerval Zanella)
- math: Remove the SVID error handling from sinh (Adhemerval Zanella)
- math: Use sinh from CORE-MATH (Adhemerval Zanella)
- math: Remove the SVID error handling from cosh (Adhemerval Zanella)
- math: Use cosh from CORE-MATH (Adhemerval Zanella)
- nptl/htl: Add missing AC_PROVIDES (Samuel Thibault)
- nptl/htl: Fix confusion over PTHREAD_IN_LIBC and __PTHREAD_NPTL/HTL (Samuel Thibault)
- nptl: Drop comment about PTHREAD_IN_LIBC (Samuel Thibault)
- elf: directly call dl_init_static_tls (Samuel Thibault)

* Mon Mar 16 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-5
- Auto-sync with upstream branch master,
  commit f6143a7848098a1d4fe4340dd6f375cf0cb9d2db:
- resolv: Move libanl symbols to libc on hurd too (Samuel Thibault)
- elf: Drop librt.so from localplt-built-dso (Samuel Thibault)
- rt: Move librt symbols to libc on hurd too (Samuel Thibault)
- htl: Use pthread_rwlock for libc_rwlock (Samuel Thibault)
- mach: Add __mach_rwlock_* (Samuel Thibault)
- configure: Remove extra ')' from b4c110022c (Adhemerval Zanella)
- configure: Fix bootstrap build after 570c46d36b (BZ 33985) (Adhemerval Zanella)
- linux: Fix aliasing violations and assert address in __check_pf (bug #33927) (Arjun Shankar)
- x86: Don't left shift negative values (Collin Funk)
- Support loading libunwind instead of libgcc_s (Adhemerval Zanella)
- configure: Repurpose have-cc-with-libunwind for clang support (Adhemerval Zanella)
- configure: Parametrize runtime libraries to support compiler-rt (Adhemerval Zanella)
- malloc: Remove lingering DIAG_POP_NEEDS_COMMENT (Adhemerval Zanella)
- conform: Add initial support for XOPEN2K24 (Collin Funk)
- conform: Add initial support for POSIX.1-2024 (Collin Funk)
- malloc: Cleanup warnings (Wilco Dijkstra)
- Document CVE-2026-3904 (Siddhesh Poyarekar)
- LoongArch: Optimize float environment functions (Deng Jianbo)
- nptl: Only issues __libc_unwind_link_get for SHARED (Adhemerval Zanella)
- x86_64: Conditionally define __sfp_handle_exceptions for compiler-rt (Adhemerval Zanella)
- test-assert-c++-variadic.cc: Disable assert_works for GCC 14.2 and 14.1 (Tomasz Kamiński)
- libio: Properly link in function _IO_wfile_doallocate in static binaries (Yunze Zhu)
- malloc: Improve memalign alignment (Wilco Dijkstra)
- feat(rtld): Allow LD_DEBUG category exclusion (Frédéric Bérat)
- elf(tls): Add debug logging for TLS operations (Frédéric Bérat)
- elf: should check result of openat with -1 not 1 (Weixie Cui)
- htl: Fix pthread_once memory ordering (Samuel Thibault)
- htl: Make sure the exit path of last thread sees all thread cleanups (Samuel Thibault)
- hurd: Check for _hurdsig_preempted_set with _hurd_siglock held (Samuel Thibault)
- htl: Call thread-specific destructors for last thread too (Samuel Thibault)
- htl: Fix checking for mutex not being recoverable (Samuel Thibault)
- benchtests: Adapt tanh (Adhemerval Zanella)
- benchtests: Adapt sinh (Adhemerval Zanella)
- benchtests: Adapt cosh (Adhemerval Zanella)
- Fix Makefile alphabetical ordering (Samuel Thibault)
- hurd; Fix return value for sigwait (Samuel Thibault)
- hurd: Fix cleaning on sigtimedwait timing out (Samuel Thibault)
- Linux: Only define OPEN_TREE_* macros in <sys/mount.h> if undefined (bug 33921) (Florian Weimer)
- malloc: Avoid accessing /sys/kernel/mm files (Wilco Dijkstra)
- misc: Fix a few typos in comments (Yury Khrustalev)
- htl: Fix race between timedrd/wrlock and unlock (Samuel Thibault)
- hurd: Take cancel_lock in critical section (Samuel Thibault)
- resolv: Avoid duplicate query if search list contains '.' (bug 33804) (Carlos Peón Costa)
- support: no_override_resolv_conf_search flag for resolver test framework (Florian Weimer)
- AArch64: Improve memset when len is 64 (Wilco Dijkstra)
- malloc: Add asserts for malloc assumptions (Wilco Dijkstra)
- tests: posix: use cpu clock for sleep (Yury Khrustalev)
- assert: Support assert as variadic macro for C++26 [PR27276] (Jonathan Wakely)
- math: Sync atanh with CORE-MATH (Adhemerval Zanella)
- math: Sync log10p1f with CORE-MATH (Adhemerval Zanella)
- math: Sync log10f with CORE-MATH (Adhemerval Zanella)
- math: Sync log2p1f with CORE-MATH (Adhemerval Zanella)
- math: Sync log1pf with CORE-MATH (Adhemerval Zanella)

* Mon Mar 02 2026 Florian Weimer <fweimer@redhat.com> - 2.43.9000-4
- Add glibc-open_tree_clone.patch for compatibility with Linux 7 UAPI headers.
- Auto-sync with upstream branch master,
  commit 4b5a74412ee6ebb69a289acd8a94ef8ddcc6baa8:
- Vectorise inverse hyperbolic special cases
- AArch64: Single and Double precision entire exp family, SVE and AdvSIMD optimisations
- manual: Document that EOPNOTSUPP and ENOTSUP are equal, not distinct (BZ 2363)
- AArch64: Vectorise SVE log/log2/log10 single and double precision special cases.
- AArch64: Single and Double precision hyperbolics, SVE and AdvSIMD optimisations
- malloc: alignment might change in future versions
- Say malloc (0) != NULL is now common; resection
- Document malloc alignment
- Document max_align_t
- manual: Fix typo in documentation of iconv character set options
- libio: Fix deadlock between freopen, fflush (NULL) and fclose (bug 24963)

* Mon Feb 23 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-3
- Auto-sync with upstream branch master,
  commit 9af18a94e051fce513972254bf97c12ae563841e:
- hurd: Define _POSIX_TIMERS to 200809L (Samuel Thibault)
- elf: Use dl-symbol-redir-ifunc.h instead _dl_strlen (Adhemerval Zanella)
- posix: execvpe: skip $PATH components that are too long [BZ #33626] (Pádraig Brady)
- Rename __unused fields to __glibc_reserved. (Jakub Jelinek)
- aarch64: Tests for locking GCS (Yury Khrustalev)
- aarch64: Lock GCS status at startup (Yury Khrustalev)
- tests: aarch64: fix makefile dependencies for dlopen tests for BTI (Yury Khrustalev)

* Mon Feb 16 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-2
- Auto-sync with upstream branch master,
  commit 288b55f4636f336cc336344e4215ead9c4d592fc:
- hurd: calling alarm() whilst handling SIGALRM can deadlock. (Mike Kelly)
- nss: Missing checks in __nss_configure_lookup, __nss_database_get (bug 28940) (Florian Weimer)
- Linux: In getlogin_r, use utmp fallback only for specific errors (Florian Weimer)
- nss: Introduce dedicated struct nss_database_for_fork type (Florian Weimer)
- nscd: Add basic test (Florian Weimer)
- support: Add support for starting and stopping nscd (Florian Weimer)
- nscd: Pass TRY_AGAIN errors in the hosts cache to clients (Florian Weimer)
- support: Add missing NSS formatting and checking functions (Florian Weimer)
- support: Clean up NSS formatting and checking functions (Florian Weimer)
- include: isolate __O_CLOEXEC flag for sys/mount.h and fcntl.h (DJ Delorie)
- x86: Build tst-gnu2-tls2-x86* iff compiler supports TLS descriptor (Adhemerval Zanella)
- hurd: _hurd_intr_rpc_mach_msg() might not preserve the correct reply port (Mike Kelly)
- hppa: Fix type punning in sysdeps/hppa/dl-fptr.c [BZ 33888] (John David Anglin)
- Use Linux 6.19 in build-many-glibcs.py (Joseph Myers)
- x86-64: Use 32-bit zero idiom for shorter encoding (George Hu)

* Mon Feb 09 2026 Frédéric Bérat <fberat@redhat.com> - 2.43.9000-1
- Auto-sync with upstream branch master,
  commit af79874ffd4d1f79bd0c040257320d1a6fe6a452:
- SHARED-FILES: Update Unicode version to 17.0.0. (Carlos O'Donell)
- malloc: Remove unused tcache code from unsorted bin scan (Wilco Dijkstra)
- tests: aarch64: clean up BTI and GCS tests (Yury Khrustalev)
- tests: aarch64: move BTI tests to linux/aarch64 folder (Yury Khrustalev)
- tst-{pthread|sched}-affinity-inheritance: Only use in-mask CPUs in affinity mask. (Stefan Liebler)
- hurd: Take cancel_lock in critical section (Samuel Thibault)
- malloc: Extend malloc function hiding to tst-memalign-{2,3} (BZ #32366) (Adhemerval Zanella)
- elf: Build tst-gnu2-tls2 iff compiler supports TLS descriptor (Adhemerval Zanella)
- x86: Fix for cache computation on Hygon under hypervisors (Jiamei Xie)
- support: Also put libaudit, libcap into the testroot if present (Florian Weimer)
- Rules: Set up test infrastructure if tests-container is set (Florian Weimer)
- hurd: Test FPU preservation on double-signal delivery (Samuel Thibault)
- hurd: handling pending signals could result in corruption of FPU state (Mike Kelly)
- gnulib: sync comment from upstream (Paul Eggert)
- AArch64: Add if('fastmath') to math-vector-fortran.h [BZ #33226] (Wilco Dijkstra)
- AArch64: Optimize memcpy for Kunpeng 950 processor (Weihong Ye)
- Don't include <bits/openat2.h> directly (bug 33848) (Andreas Schwab)
- posix: avoid a cast in regex syntax bit definitions (Collin Funk)
- elf: Add test case for LD_PROFILE/LD_PROFILE_OUTPUT interaction (Florian Weimer)
- support: Add support_spawn_wrap and related functionality (Florian Weimer)
- arm: Fix tst-gnu2-tls2 (Adhemerval Zanella)
- linux: use PIDFD_GET_INFO ioctl for pidfd_getpid() if available (Luca Boccassi)
- elf: Fix ambiguous error message for --f in sotruss [BZ #25257] (Avinal Kumar)
- powerpc: Add math-use-builtins-f{max,min}.h (Adhemerval Zanella)
- math: Optimize f{max,min}imum_mag_num{f,l,f128} (Adhemerval Zanella)
- math: Optimize f{max,min}imum_mag{f,l,f128} (Adhemerval Zanella)
- math: Optimize f{max,min}imum_num{f,l,f,f128} (Adhemerval Zanella)
- math: Optimize f{max,min}imum{f,l,f128} (Adhemerval Zanella)
- math: Order signed zeros in f{max,min}mag{f,l,f128} (Adhemerval Zanella)
- math: Order signed zeros in f{max,min}{f,l,f128} (Adhemerval Zanella)
- i386: Remove f{max,min} assembly implementations (Adhemerval Zanella)
- x86_64: Remove f{max,min} assembly implementations (Adhemerval Zanella)
- math: Simplify f{max,min}mag template (Adhemerval Zanella)
- math: Simplify f{max,min} template (Adhemerval Zanella)
- x86: Add __issignalingl inline (Adhemerval Zanella)
- math: Add __issignaling inline (Wilco Dijkstra)
- manual: Document //TRANSLIT and //IGNORE support in iconv_open [BZ #3794] (Avinal Kumar)
- manual: Document that iconv buffers may not overlap (Florian Weimer)
- stdio-common: Assume support for 'long long' (Alejandro Colomar)
- hurd: copy over start/end and entry too on fork (Samuel Thibault)
- manual: Fix some typos in the Threads chapter. (Collin Funk)
- manual: Fix some typos in the Low-Level Terminal Interface chapter. (Collin Funk)
- riscv: Disable multiarch memset variants when !IS_IN(libc) (Yao Zihong)
- ﻿riscv: Disable multiarch memcpy variants when !IS_IN(libc) (Yao Zihong)
- posix: Run tst-wordexp-reuse-mem test (Florian Weimer)
- manual: Updates for the dynamic linker hardening recommendations (Florian Weimer)
- dlfcn: Add dlinfo request type RTLD_DI_ORIGIN_PATH (bug #24298) (Arjun Shankar)
- po: Incorporate translatins (nl updated, ar new) (Andreas K. Hüttel)
- Fix ldbl-128ibm ceill, floorl, roundl and truncl zero-sign handling (Aurelien Jarno)
- malloc: Correct Makefile sorting glitches (Florian Weimer)
- support: Reinitialize containers if /etc is present (Florian Weimer)
- support: Add support_hardcoded_paths_in_test (Florian Weimer)
- support: Fix memory leaks in support_subprogram, support_subprogram_wait (Florian Weimer)
- stdlib: Do not run tst-system subtest with RLIMIT_NPROC as root (Florian Weimer)
- version.h: Increase version number (Andreas K. Hüttel)
- NEWS: add 2.44 section (Andreas K. Hüttel)

* Tue Jan 27 2026 Frédéric Bérat <fberat@redhat.com> - 2.43-2
- Enable package notes for glibc and its DSOs (RHBZ#2362272)

* Mon Jan 26 2026 Frédéric Bérat <fberat@redhat.com> - 2.43-1
- Auto-sync with upstream branch master,
  commit 144ba302089cff5a2f2e1c9e1280faea9da9f8cc:
- po: Incorporate translatins (nl updated, ar new) (Andreas K. Hüttel)
- Fix ldbl-128ibm ceill, floorl, roundl and truncl zero-sign handling (Aurelien Jarno)
- NEWS: add new section 2.43.1 (Andreas K. Hüttel)
- Replace advisories directory with file ADVISORIES (Andreas K. Hüttel)
- Create ChangeLog.old/ChangeLog.32 (Andreas K. Hüttel)
- version.h, include/features.h: Increase version number (Andreas K. Hüttel)
- contrib.texi: Add missing accent (Andreas K. Hüttel)
- tst-cond23: add <support/test-driver.h> include (Aurelien Jarno)
- install.texi, INSTALL: update versions (Andreas K. Hüttel)
- contrib.texi: Updates (Andreas K. Hüttel)
- NEWS: Insert list of fixed security advisories (Andreas K. Hüttel)
- NEWS: Mention build issues due to const-preserving macros (Andreas K. Hüttel)
- NEWS: Insert list of fixed bugs (Andreas K. Hüttel)
- NEWS: Editorial changes (Andreas K. Hüttel)
- NEWS: Additional items and minor consolidation (Andreas K. Hüttel)
- NEWS: Group ISO C23 related changes (Andreas K. Hüttel)
- po: Incorporate translations (Andreas K. Hüttel)
- Update advisory text for GLIBC-SA-2026-0003 (Adhemerval Zanella)
- Add advisory text for CVE-2025-15281 (Carlos O'Donell)
- posix: Reset wordexp_t fields with WRDE_REUSE (CVE-2025-15281 / BZ 33814) (Adhemerval Zanella)
- libc.pot: regenerate (Andreas K. Hüttel)
- Linux: fix tst-copy_file_range-large failure in 32-bit glibc build on 64-bit kernel [BZ 33790] (Xi Ruoyao)

* Mon Jan 19 2026 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-25
- Auto-sync with upstream branch master,
  commit 7b543dcdf97d07fd4346feb17916e08fe83ad0ae:
- elf: Ignore LD_PROFILE if LD_PROFILE_OUTPUT is not set (bug 33797) (Florian Weimer)
- hurd: make __thread_set_pcsptp align stack (Samuel Thibault)
- Update advisory text for CVE-2026-0951 (Carlos O'Donell)
- Add advisory text for CVE-2026-0951 (Carlos O'Donell)
- Add advisory text for CVE-2026-0861 (Siddhesh Poyarekar)
- resolv: Fix NSS DNS backend for getnetbyaddr (CVE-2026-0915) (Carlos O'Donell)
- memalign: reinstate alignment overflow check (CVE-2026-0861) (Siddhesh Poyarekar)
- malloc: Add tst-mallocfork to tests-exclude-threaded exception list (Arjun Shankar)
- aarch64: Fix LD_AUDIT with GCS in permissive mode (Adhemerval Zanella)
- aarch64: Add LD_PRELOAD tests for GCS handling (Adhemerval Zanella)
- aarch64: Add LD_AUDIT tests for BTI handling (Adhemerval Zanella)
- aarch64: Add LD_PRELOAD tests for BTI handling (Adhemerval Zanella)
- Revert "x86: Do not use __builtin_fpclassify for _Float64x/long double" (Adhemerval Zanella)
- Revert "x86: Do not use __builtin_isinf_sign for _Float64x/long double" (Adhemerval Zanella)
- aarch64: update NEWS for 2.43 release (Yury Khrustalev)
- aarch64: Add LD_DEBUG=security to log BTI and GCS warnings (Yury Khrustalev)
- tst-if_nameindex.c: Fix minimum buffer size (Samuel Thibault)
- ldbl-128ibm-compat: Add local aliases for printf family symbols (Sachin Monga)
- math: Fix powerpc64le -Os build after 6b7067460f (Adhemerval Zanella)
- x86: Fix x86_64 build failure with -Os (BZ 33367) (Adhemerval Zanella)
- math: Sync acosh from CORE-MATH (Adhemerval Zanella)
- math: Sync atanh from CORE-MATH (Adhemerval Zanella)
- math: Sync asinh from CORE-MATH (Adhemerval Zanella)
- aarch64: Fix error messages for GCS and BTI incompatible modules (Yury Khrustalev)

* Mon Jan 19 2026 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-24
- Removed previously added reverts as they were committed upstream

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 2.42.9000-23
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Tue Jan 13 2026 Florian Weimer  <fweimer@redhat.com> - 2.42.9000-22
- Revert <math.h> changes for fpclassify et al. because of C++ bugs (#2428799)

* Mon Jan 12 2026 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-21
- Auto-sync with upstream branch master,
  commit e539a269990dac3ff4d2432c0eb6966a5ee4f274:
- hurd: Fix sigreturn clobbering some xmm registers (Samuel Thibault)
- Linux: test sizes larger than UINT_MAX for copy_file_range (Xi Ruoyao)
- Update the bundled <linux/fuse.h> userspace header from Linux 6.18 (Xi Ruoyao)
- Linux: fix copy_file_range test on Linux >= 6.18 (Xi Ruoyao)
- Switch currency symbol for the bg_BG locale to euro (Florian Weimer)

* Fri Jan 09 2026 Florian Weimer  <fweimer@redhat.com> - 2.42.9000-20
- Work around GCC problem that makes diagnostics pragmas ineffective (#2426825)

* Thu Jan 08 2026 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-19
- Auto-sync with upstream branch master,
  commit 755798985d0dc2438c546851f926087158955614:
- aarch64: Fix PT_GNU_PROPERTY checks for static exe (BZ 33713)
- tst-sig-redzone: Decorate assembly function
- hurd: check that signal processing does not hurt the x86_64 redzone
- hurd: also test mmx state restoration
- mach/hurd: add `bits/in.h`
- Better terminology for ‘long double’ in manual
- Update copyright dates not handled by scripts/update-copyrights
- Update copyright dates with scripts/update-copyrights
- Pass glibc pre-commit checks
- malloc_info: fix closing </sizes> tag typo
- LoongArch: Use generic __builtin_trap in abort.
- malloc: Fix clang build after 1c588a2187
- elf: Fix elf/tst-decorate-maps on aarch64 after 321e1fc73f
- misc: Enable tst-atomic for clang
- math: Use math_opt_barrier on ldbl-128 powl underflow/overflow handling
- stdio: Fix tst-vfprintf-user-type on clang
- x86: Do not use __builtin_isinf_sign for _Float64x/long double
- x86: Do not use __builtin_fpclassify for _Float64x/long double
- resolv: Add test for NOERROR/NODATA handling [BZ #14308]

* Wed Jan  7 2026 DJ Delorie <dj@redhat.com> - 2.42.9000-18
- Improve robustness of glibc32 build. (#2427390)

* Mon Dec 22 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-17
- Auto-sync with upstream branch master,
  commit 0b8a996f44b5f4c02991f02cd12bf05b17db4576:
- riscv: Add RVV memset for both multiarch and non-multiarch builds (Yao Zihong)
- stdlib: Avoid strlen plt with clang (Adhemerval Zanella)
- math: Do not use __builtin_isgreater* and __builtin_isless* on clang (Adhemerval Zanella)
- elf: Support vDSO with more than one PT_LOAD with v_addr starting at 0 (BZ 32583) (Adhemerval Zanella)
- nptl: Make pthread_{clock, timed}join{_np} act on all cancellation (BZ 33717) (Adhemerval Zanella)
- support: Add support_thread_state_wait (Adhemerval Zanella)
- nptl: Remove INVALID_TD_P (Adhemerval Zanella)
- nptl: Do not use pthread set_tid_address as state synchronization (BZ #19951) (Adhemerval Zanella)
- nptl: Set cancellation type and state on pthread_exit (BZ #28267) (Adhemerval Zanella)
- nptl: Use __futex_abstimed_wait64 on pthread_create (BZ 33715) (Adhemerval Zanella)
- build-many-glibcs.py: Fix s390x-linux-gnu. (Stefan Liebler)
- hurd/i386: Remove stale __GNUC_PREREQ (6, 0) test from tls.h (Uros Bizjak)
- nptl: Optimize trylock for high cache contention workloads (BZ #33704) (Sunil K Pandey)
- Regenerate sysdeps/x86_64/configure (Adhemerval Zanella)
- x86_64: Fix mark-plt configure test (Adhemerval Zanella)
- math: Fix potential underflow on ldbl-128 erfl (Adhemerval Zanella)
- atomic: Reinstate HAVE_64B_ATOMICS configure check (Wilco Dijkstra)
- malloc: Improve thp_init (Wilco Dijkstra)
- linux: Update kernel version to 6.17 in tst-openat2-consts.py (Adhemerval Zanella)
- Updates struct tcp_info and TCP_AO_XX corresponding struct from 6.17 to netinet/tcp.h (Jiayuan Chen)
- malloc: set default tcache fill count to 16 (Dev Jain)
- malloc: Remove fastbin comments (Dev Jain)
- malloc: Remove fastbin infrastructure (Dev Jain)
- malloc: Remove do_check_remalloced_chunk (Dev Jain)
- malloc: remove fastbin code from malloc_info (Dev Jain)
- malloc: remove fastbin code from do_check_malloc_state (Dev Jain)
- malloc: remove mallopt fastbin stats (Dev Jain)
- malloc: remove allocation from fastbin, and trim_fastbins (Dev Jain)
- malloc: remove malloc_consolidate (Dev Jain)
- malloc: remove fastbin tests (Dev Jain)
- Deprecate s390-linux-gnu (31bit) (Stefan Liebler)
- benchtests: Add pthread mutex trylock recursive throughput test (BZ #33704) (Sunil K Pandey)
- benchtests: Refactor pthread trylock throughput test (BZ #33704) (Sunil K Pandey)

* Mon Dec 15 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-16
- Auto-sync with upstream branch master,
  commit ded9c1e525f2d69a81e61c34c29077fed7df658c:
- benchtests: Add pthread mutex trylock throughput test (BZ #33704) (Sunil K Pandey)
- posix: Fix getconf symbolic constants defined in limits.h (BZ# 29147) (Adhemerval Zanella Netto)
- configure: use TEST_CC to check for --depaudit (Adhemerval Zanella)
- configure: use TEST_CC to check for --no-error-execstack (Adhemerval Zanella)
- manual: Fix madvise typo in mseal documentation (Florian Weimer)
- malloc: Enable 2MB THP by default on Aarch64 (Dev Jain)
- malloc: Enable 2MB THP by default on Aarch64 (Dev Jain)
- malloc: Do not make out-of-bounds madvise call on non-aligned heap (Dev Jain)
- linux: Add openat2 (BZ 31664) (Adhemerval Zanella)
- malloc: Extend malloc function hiding to tst-reallocarray (BZ #32366) (Adhemerval Zanella)
- malloc: Extend malloc function hiding to tst-pvalloc (BZ #32366) (Adhemerval Zanella)
- configure: Enable experimental support for clang (Adhemerval Zanella)
- configure: Only use -Wno-discarded-qualifiers iff compiler supports it (Adhemerval Zanella)
- Handle clang -Wignored-attributes on weak aliases (Adhemerval Zanella)
- build-many-glibcs.py: Include URL in download exception (Florian Weimer)
- x32: Implement prctl in assembly (H.J. Lu)
- build-many-glibcs.py: Switch Git URLs to https:// (Florian Weimer)

* Mon Dec 08 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-15
- Auto-sync with upstream branch master,
  commit 866fa41ef8521ce94ffdacfd6f1f67737899d5c9:
- libio: null terminate the buffer upon initial allocation in getdelim (Collin Funk)
- aarch64: Implement AdvSIMD and SVE rsqrt(f) routines (James Chesterman)
- benchtests: Add benchtests for rsqrt (James Chesterman)
- benchtests: Add benchtests for rsqrtf (James Chesterman)
- i386: Fix fmod/fmodf/remainder/remainderf for gcc-12 (Adhemerval Zanella)
- nptl: Check alignment of pthread structs (Wilco Dijkstra)
- aarch64: Optimise AdvSIMD atanhf (James Chesterman)
- aarch64: Optimise AdvSIMD asinhf (James Chesterman)
- aarch64: Optimise AdvSIMD acoshf (James Chesterman)
- aarch64: Add tests for glibc.cpu.aarch64_bti behaviour (Yury Khrustalev)
- aarch64: Support enforcing BTI on dependencies (Yury Khrustalev)
- aarch64: Add configure checks for BTI support (Yury Khrustalev)
- aarch64: fix makefile formatting (Yury Khrustalev)
- aarch64: Optimise AdvSIMD log10 (James Chesterman)
- aarch64: Optimise AdvSIMD log2 (James Chesterman)
- aarch64: Optimise AdvSIMD log (James Chesterman)
- aarch64: Optimise AdvSIMD log1p (James Chesterman)
- aarch64: Optimise AdvSIMD log10f (James Chesterman)
- aarch64: Optimise AdvSIMD log2f (James Chesterman)
- aarch64: Optimise AdvSIMD logf (James Chesterman)
- aarch64: Optimise AdvSIMD log1pf (James Chesterman)
- int128: Check BITS_PER_MP_LIMB == 32 instead of __WORDSIZE == 32 (H.J. Lu)
- time: Add TIME_MONOTONIC, TIME_ACTIVE, and TIME_THREAD_ACTIVE (Adhemerval Zanella)
- Use Linux 6.18 in build-many-glibcs.py (Joseph Myers)
- misc: fix some typos (Yury Khrustalev)
- Use 64-bit atomic on sem_t with 8-byte alignment [BZ #33632] (H.J. Lu)
- scripts: Support custom Git URLs in build-many-glibcs.py (Yury Khrustalev)
- scripts: Support custom FTP mirror URL in build-many-glibcs.py (Yury Khrustalev)
- strops: use strlen instead of strchr for string length (Kacper Piwiński)
- nptl: tests: Fix test-wrapper use in tst-dl-debug-tid.sh (Yury Khrustalev)
- Fix allocation_index increment in malloc_internal (Osama Abdelkader)

* Mon Dec 01 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-14
- Auto-sync with upstream branch master,
  commit f9e61cd446d45016e20b6fe85ab87364ebdbec1b:
- NEWS: Add new generic fma/fmaf note (Adhemerval Zanella)
- iconvdata: Fix invalid pointer arithmetic in ANSI_X3.110 module (Florian Weimer)
- Define C23 header version macros (Joseph Myers)
- math: New generic fmaf implementation (Adhemerval Zanella)
- Linux: Ignore PIDFD_GET_INFO in tst-pidfd-consts (Florian Weimer)
- math: Sync atanh from CORE-MATH (Adhemerval Zanella)
- aarch64: make GCS configure checks aarch64-only (Yury Khrustalev)
- math: New generic fma implementation (Adhemerval Zanella)
- stdlib: Remove longlong.h (Adhemerval Zanella)
- Add umul_ppmm to gmp-arch.hdoc (Adhemerval Zanella)
- Add add_ssaaaa and sub_ssaaaa to gmp-arch.h (Adhemerval Zanella)
- Add gmp-arch and udiv_qrnnd (Adhemerval Zanella)
- Add new math improvemenst to NEWS (Adhemerval Zanella)
- scripts: Fix minor lint warnings in build-many-glibcs.py (Yury Khrustalev)
- malloc: Add threaded variants of single-threaded malloc tests (Arjun Shankar)
- support: Add support for running tests in a multi-threaded environment (Arjun Shankar)

* Mon Nov 24 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-13
- Auto-sync with upstream branch master,
  commit 0f7b73f2ed70e783cd02ab77503645b03ee1d332:
- htl: Fix conditions for thread list variables (Samuel Thibault)
- pthread: Simplify condition for hidden proto (Samuel Thibault)
- htl: move c11 symbols into libc. (gfleury)
- htl: Also use __libc_thread_freeres to clean TLS state (Samuel Thibault)
- benchtests: Fix bench-build after cd748a63ab (Adhemerval Zanella)
- linux: Handle EINVAL as unsupported on tst-pidfd_getinfo (Adhemerval Zanella)
- bench-malloc-thread: Add libm for powf (Adhemerval Zanella)
- benchtests: Remove clang warnings (Adhemerval Zanella)
- benchtests: Add attribute_optimize (Adhemerval Zanella)
- benchtests: Use __f128 on ilogbf128-inputs constants (Adhemerval Zanella)
- Enable --enable-fortify-source with clang (Adhemerval Zanella)
- configure: Only use -fno-fp-int-builtin-inexact if compiler supports it (Adhemerval Zanella)
- benchtests: Add fmaf benchtests (Adhemerval Zanella)
- math: Remove ldbl-96 fma implementation (Adhemerval Zanella)
- benchtests: Add fma benchtests (Adhemerval Zanella)
- htl: Move pthread_atfork compatibility symbol to libc (Samuel Thibault)
- htl: move pthread_spin_{destroy, lock, init, trylock, unlock) and remove _pthread_spin_lock, into libc. (gfleury)
- Implement C23 const-preserving standard library macros (Joseph Myers)
- Check if linker supports -Wl,--undefined-version (Adhemerval Zanella)
- nptl: Replace FALLTHROUGH with [[fallthrough]] (Adhemerval Zanella)
- hurd: Add missing free_sized and free_aligned_sized (Samuel Thibault)
- Use __fstat64_time64 in __fts64_children_time64 (bug 33653) (Andreas Schwab)
- malloc: Use _int_free_chunk in tcache_thread_shutdown (Wilco Dijkstra)
- math: Sync atanh from CORE-MATH (Adhemerval Zanella)
- malloc: add free_sized and free_aligned_sized from C23 (Justin King)
- math: Sync acosh from CORE-MATH (Adhemerval Zanella)
- linux/termios: test the kernel-side termios canonicalization (H. Peter Anvin)
- nss: Remove effectively unused __nss_*_database variables (Florian Weimer)
- AArch64: Remove WANT_SIMD_EXCEPT from aarch64 AdvSIMD math routines (Dylan Fleming)
- AArch64: Fix and improve SVE pow(f) special cases (Pierre Blanchard)
- AArch64: fix SVE tanpi(f) [BZ #33642] (Pierre Blanchard)
- htl: move pthread_hurd_cond_timedwait_np, pthread_hurd_cond_wait_np into libc. (gfleury)
- htl: move pthread_getname_np/setname_np into libc. (gfleury)
- htl: fix compatibility (gfleury)
- Add new AArch64 HWCAP3 definitions from Linux 6.17 to bits/hwcap.h (Adhemerval Zanella)
- malloc: Simplify tst-free-errno munmap failure test (Arjun Shankar)
- Remove support for lock elision. (Stefan Liebler)
- nss: Remove effectively unused struct nss_database_default_cache (Florian Weimer)
- nss: Clean up function pointer/void * unions (Florian Weimer)
- linux/termios: factor out the kernel interface from termios_internal.h (H. Peter Anvin)
- linux/termios: clear k_termios.c_cflag & CIBAUD for non-split speed [BZ 33340] (H. Peter Anvin)
- manual: don't use the FSF's old address in license text. (Collin Funk)
- posix: execvpe: fix UMR with file > NAME_MAX [BZ #33627] (Pádraig Brady)
- configure: Remove for redirection of built-in functions (Adhemerval Zanella)
- math: Handle fabsf128 !__USE_EXTERN_INLINES (Adhemerval Zanella)
- x86: Fix strstr ifunc on clang (Adhemerval Zanella)
- x86: Use -mavx instead of -msse2avx (Adhemerval Zanella)
- math: Don't redirect inlined builtin math functions (Adhemerval Zanella)
- Update COPYING, COPYING.LIB from gnulib, using gnulib file names (Florian Weimer)
- Add COPYINGv3 with the GPL version 3 text (Florian Weimer)
- Reference COPYING.LIB in <sframe.h> copyright header (Florian Weimer)
- htl: move pthread_create to into libc (Samuel Thibault)
- htl: Move __pthread_enable/disable_asynccancel into libc (Samuel Thibault)
- hurd: Fix getting rlimit in _hurd_alloc_fd (Samuel Thibault)

* Mon Nov 17 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-12
- Auto-sync with upstream branch master,
  commit c7d699b55b4e2f5644495a156b0d778105a5e4e3:
- htl: Add missing include (Samuel Thibault)
- loongarch: Remove TLS_TCB_ALIGN (Samuel Thibault)
- hurd: Fix restoring SSE state on signal (Samuel Thibault)
- Remove TLS_TCB_ALIGN and TLS_INIT_TCB_ALIGN (Samuel Thibault)
- math: Optimize frexpl (intel96) with fast path for normal numbers (Osama Abdelkader)
- Revert __HAVE_64B_ATOMICS configure check (Adhemerval Zanella)
- x86: Increase allowable TSX abort rate to 6%. (Carlos O'Donell)
- htl: Remove errno and herrno from libpthread (Samuel Thibault)
- htl: Drop pthread-functions infrastructure (Samuel Thibault)
- htl: Move __pthread_cleanup_stack out of libc_pthread_init.c (Samuel Thibault)
- htl: move {,_IO_}f{,un,try}lockfile implementation into libc (Samuel Thibault)
- linux: Add mseal to mips32 nofpu abilist (Adhemerval Zanella)
- hppa: Consistently reference LGPL in copyright header (Florian Weimer)

* Thu Nov 13 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-11
- Auto-sync with upstream branch master,
  commit 1f79bc48382cc204a9cb0eae1d3cca2515af1f3c:
- Change fromfp functions to return floating types following C23 (bug 28327) (Joseph Myers)
- math: Remove float_t and double_t [BZ #33563] (Wilco Dijkstra)
- math: Remove ldbl-128/s_fma.c (Wilco Dijkstra)
- linux: Add mseal syscall support (Adhemerval Zanella)
- aarch64: fix includes in SME tests (Yury Khrustalev)
- LoongArch: Call elf_ifunc_invoke for R_LARCH_IRELATIVE in elf_machine_rela (Xi Ruoyao)
- hurd: Drop remnants of cthreads (Samuel Thibault)
- cdefs: Fix some typos in comments. (Bruno Haible)
- stdlib: Do not define once_flag, ONCE_FLAG_INIT for C++ (Florian Weimer)
- x86-64: Fix a typo in fesetenv.c [BZ #33619] (H.J. Lu)
- Set Prefer_No_AVX512 flag for hygon platform (Xie jiamei)
- math: Optimize frexpl (binary128) with fast path for normal numbers (Osama Abdelkader)
- math: Optimize frexp (binary64) with fast path for normal numbers (Osama Abdelkader)
- math: Optimize frexpf (binary32) with fast path for normal numbers (Osama Abdelkader)
- benchtests: Add benchmarks for frexp functions (Osama Abdelkader)
- math: Sync acosh from CORE-MATH (Adhemerval Zanella)
- Filter out internal abort during ld.so build (Adhemerval Zanella)
- x86: Fix THREAD_GSCOPE_RESET_FLAG build on clang (Adhemerval Zanella)
- x86: Adapt "%v" usage on clang to emit VEX enconding (Adhemerval Zanella)
- x86: math: Use of __libgcc_cmp_return__ iff compiler supports it (Adhemerval Zanella)
- string: Check if attribute can declared after function declaration (Adhemerval Zanella)
- nss: Suppress clang -Wstring-plus-int on __nss_shlib_revision definition (Adhemerval Zanella)
- stdlib: Remove mp_clz_tab.c (Adhemerval Zanella)
- hurd: make setpriority clamp nice values to 0..2*NZERO-1 [BZ #33614] (Samuel Thibault)
- Revert "hurd: Make rename refuse trailing slashes [BZ #32570]" (Samuel Thibault)
- Add missing $(rpath-link) to elf/ld.so --library-path (Samuel Thibault)
- Add missing $(rpath-link) to /elf/ld.so --library-path (Samuel Thibault)
- nss: Add ERANGE testing to tst-nss-test4 (bug 33361) (Carlos O'Donell)
- aarch64: Remove $(aarch64-bti) check (Florian Weimer)

* Mon Nov 10 2025 Florian Weimer  <fweimer@redhat.com> - 2.42.9000-10
- Do not define once_flag in <stdlib.h> for C++ (#2413097)

* Fri Nov 07 2025 Arjun Shankar <arjun@redhat.com> - 2.42.9000-9
- Auto-sync with upstream branch master,
  commit 58a31b4316f1f687184eb147ffa1c676bc6a190e:
- posix: Fix invalid flags test for p{write,read}v2
- support: Exit on consistency check failure in resolv_response_add_name
- AArch64: Fix instability in AdvSIMD sinh
- AArch64: Fix instability in AdvSIMD tan
- AArch64: Optimise SVE scalar callbacks
- support: Fix FILE * leak in check_for_unshare_hints in test-container
- i386: Simplify powl computation for small integral y [BZ #33586]
- math: Remove the SVID error handling from tgammaf
- math: Remove the SVID error handling from lgammaf/lgammaf_r
- Add FD_PIDFS_ROOT from Linux 6.17 to bits/fcntl-linux.h
- Add AT_EXECVE_CHECK from Linux 6.14 to bits/fcntl-linux.h
- Add AT_HANDLE_CONNECTABLE from Linux 6.13 to bits/fcntl-linux.h
- linux: Update statx-generic.h with linux 6.16
- linux: Update statx-generic.h with linux 6.14
- linux: Add STATX_WRITE_ATOMIC/STATX_ATTR_WRITE_ATOMIC definitions to generic statx
- linux: Add STATX_SUBVOL definition to generic statx
- linux: Add STATX_DOALIGN definition to generic statx
- linux: Add STATX_MNT_ID_UNIQUE definition to generic statx
- Update syscall lists for Linux 6.17
- Update PIDFD_* constants for Linux 6.17
- Update kernel version to 6.17 in header constant tests
- math: Remove the SVID error handling from atan2f
- Add feature test macros for POSIX.1-2024.
- Rename fromfp files in preparation for changing types for C23
- Add C23 long_double_t, _FloatN_t
- riscv: Add vector registers to __SYSCALL_CLOBBERS
- Regenerate charmap-kw.h and locfile-kw.h with gperf 3.3
- math: Remove the SVID error handling wrapper from sqrt
- math: Remove the SVID error handling from sinhf
- math: Remove the SVID error handling from remainder
- math: Remove the SVID error handling from remainderf
- nptl: Remove ATOMIC_EXCHANGE_USES_CAS usage
- Define __HAVE_64B_ATOMICS from compiler support
- atomic: Consolidate atomic_write_barrier implementation
- atomic: Consolidate atomic_read_barrier implementation
- atomic: Consolidate atomic_full_barrier implementation
- microblaze: Remove USE_ATOMIC_COMPILER_BUILTINS definition
- alpha: Remove USE_ATOMIC_COMPILER_BUILTINS definition
- sh: Move atomic-machine to generic sysdep
- riscv: Consolidade atomic-machine.h and remove ununsed atomic macros
- powerpc: Consolidate atomic-machine.h
- loongarch: Consolidate atomic-machine.h and remove ununsed atomic macros
- m68k: Consolidade atomic-machine.h and Remove ununsed atomic macros
- hppa: Move atomic-machine to generic sysdep
- arm: Consolidate atomic-machine.h and Remove ununsed atomic macros
- x86: Remove ununsed atomic macros
- sparc: Remove ununsed atomic macros
- s390: Remove ununsed atomic macros
- or1k: Remove ununsed atomic macros
- mips: Remove ununsed atomic macros
- csky: Remove ununsed atomic macros
- arc: Remove ununsed atomic macros
- aarch64: Remove ununsed atomic macros
- Build programs in $(others-noinstall) like tests if libgcc_s is available
- Support assert as a variadic macro for C23
- docs: Add dynamic linker environment variable docs
- tls: Add debug logging for TLS and TCB management
- riscv: Add Zbkb optimized repeat_bytes helper
- math: Remove xfail from pow test [BZ #33563]
- math: Fix pow special case [BZ #33563]
- math: Fix powf special case [BZ #33563]
- debug: mark __libc_message_wrapper as always inline
- aarch64: fix cfi directives around __libc_arm_za_disable
- cdefs: allow __attribute__ on tcc
- Cleanup some recently added whitespace.
- riscv: memcpy_noalignment: Reorder to store via a3, then bump a3
- riscv: memcpy_noalignment: Fold SZREG/BLOCK_SIZE alignment to single andi
- riscv: memcpy_noalignment: Make register allocation Zca-friendly
- math: Remove the SVID error handling wrapper from yn/jn
- math: Remove the SVID error handling wrapper from y1/j1
- math: Remove the SVID error handling wrapper from y0/j0
- math: Remove the SVID error handling from coshf
- math: Remove the SVID error handling from atanhf
- math: Remove the SVID error handling from acoshf
- math: Remove the SVID error handling from asinf
- math: Remove the SVID error handling from acosf
- math: Remove the SVID error handling from log10f
- m68k: Remove SVID error handling on fmod
- m68k: Avoid include e_fmod.c on fmod/remainder implementation
- m68k: Remove the SVID error handling from fmodf
- i386: Remove the SVID error handling from fmodf
- i386: Remove the SVID error handling from fmod
- x86: fix wmemset ifunc stray '!' (bug 33542)
- Updates struct tcp_zerocopy_receive from 5.11 to netinet/tcp.h.
- aarch64: Fix tst-ifunc-arg-4 on clang-18
- Enable --no-undefined-version by default
- Supress unused command arguments warning with clang
- Annotate swtich fall-through
- argp: Move attribute_hidden to argp-fmtstream.h
- argp: Expand argp_usage, _option_is_short, and _option_is_end
- Replace count_leading_zeros with stdc_leading_zeros
- malloc: Remove unused tcache_set_inactive
- include: Sync gnulib intprops
- i386: Build s_erf_common.c with -fexcess-precision=standard
- Build programs in $(others-noinstall) like tests
- Fix incorrect setrlimit return value checks in tests
- Rename uimaxabs to umaxabs (bug 33325)

* Mon Oct 27 2025 Patsy Griffin <patsy@redhat.com> - 2.42.9000-8
- Auto-sync with upstream branch master,
  commit 013f5167b9c091dc78779841c3ca1c6c2f218ff2.
- math: Consolidate CORE-MATH double-double routines
- math: Consolidate erf/erfc definitions
- math: Consolidate internal erf/erfc tables
- math: Use erfc from CORE-MATH
- math: Use erf from CORE-MATH
- math: Use tgamma from CORE-MATH
- math: Use lgamma from CORE-MATH
- math: Move atanh internal data to separate file
- math: Consolidate acosh and asinh internal table
- math: Use atanh from CORE-MATH
- math: Use asinh from CORE-MATH
- math: Use acosh from CORE-MATH
- Linux: fix tst-copy_file_range-large test on 32-bit platforms.
- x86: Disable AVX Fast Unaligned Load on Hygon 1/2/3
- ppc64le: Power 10 rawmemchr clobbers v20 (bug #33091)
- malloc: fix large tcache code to check for exact size match
- Fix configure from ab22e5ec37396f6c6f29d3e3306f6fcc2ebe9d49
- misc: Fix clang -Wstring-plus-int warnings on syslog
- sprof: fix -Wformat warnings on 32-bit hosts
- various fixes detected with -Wdouble-promotion
- posix: Fix memory leak a memory leak in glob.
- plot_strings.py: Replace np.complex with complex
- malloc: avoid need for tcache == NULL checks
- sprof: check pread size and offset for overflow
- Simplify powl computation for small integral y [BZ #33411]
- sunrpc: Fix clang build
- math: Fix compare sort function on compoundn
- gmon: Only used -fno-tree-loop-distribute-patterns if compiler supports it
- termios: Suppress clang -Winitializer-overrider on ___cbaud_to_speed
- stdio: Only use __va_arg_pack if compiler supports it
- elf: Fix tunable handing with clang
- elf: Suppress unused function clang warning for __ifunc_resolver
- support: Handle clang support/dtotimespec.c on dtotimespec
- stdio: Fix -Wtautological-constant-out-of-range-compare on clang
- math: Suppress more aliases builtin type conflicts
- support: Use CHAR_MAX as maximum value
- math: Suppress clang -Wincompatible-library-redeclaration on s_llround
- math: use fabs on __ieee754_lgamma_r
- math: Suppress clang -Wabsolute-value warning on math_check_force_underflow
- catgets: Remove catgets/config.h
- iconvdata: Fix clang -Wstring-plus-int clang warning
- elf: Fix clang -Wstring-plus-int on rtld.c
- sunrpc: Suppress clang -Wgnu-variable-sized-type-not-at-end warning on struct cmessage
- nptl: Fix Wincompatible-pointer-types on clang
- Suppress -Wmaybe-uninitialized only for gcc
- configure: Use -Wno-maybe-uninitialized iff compiler supports it
- Disable __USE_EXTERN_INLINES for clang
- malloc: Do not call madvise if heap's oldsize >= THP size
- microblaze: fix __syscall_cancel_arch (BZ 33547)
- locale: Fix implicit conversion on collate_finish
- posix: Only enable -Wmaybe-uninitialized suppression on gcc
- malloc: Use INT_ADD_OVERFLOW instead of __builtin_add_overflow_p
- Adjust stdint for clang-20
- Build glibc with -ftrapping-math
- linux: Fix function point cast on vDSO handling
- elf: Only define _dl_tls_allocate_active for SHARED
- Fix -Wno-ignored-attributes configure check
- aarch64: Fix gcs linker flags
- posix: Defined _POSIX_VDISABLE as integer literal
- iconvdata: Remove use of GNU old-style field designator extension
- sunrpc: Remove extra parenthesis on comparison
- stdlib: Remove -Wmaybe-uninitialized supression on setenv.c
- Make <inttypes.h> printf macros narrow arguments (bug 31470)

* Mon Oct 20 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-7
- Auto-sync with upstream branch master,
  commit 0375e6e2336a779cdddb4d11442126d366b1efc2:
- AArch64: Use math-use-builtins for roundeven(f)/lrint(f)/lround(f)
- math: Add builtin support for (l)lround(f)
- malloc: Cleanup _int_memalign
- Implement C23 memalignment

* Fri Oct 17 2025 Florian Weimer <fweimer@redhat.com> - 2.42.9000-6
- Auto-sync with upstream branch master,
  commit 850d93f514ebc3c8b62603e70586edd38a18f46b:
- math: Use binary search on lgammaf slow path
- math: Use stdbit.h instead of builtin in math_config.h
- math: Optimize fma call on log2pf1
- math: Optimize fma call on asinpif
- math: Remove erfcf fma usage
- math: Remove asinhf fma usage
- math: Optimize fma call on acospif
- math: Remove acoshf fma usage
- math: Update auto-libm-test-out-log2p1
- aarch64: clear ZA state of SME before clone and clone3 syscalls
- replace use of double by float [BZ#29326]
- posix: Avoid a stack overflow when glob is given many slashes [BZ #30635]
- i386: Use __seg_gs qualifiers in PTR_{MANGLE,DEMANGLE}() macros
- x86_64: Use __seg_fs qualifiers in PTR_{MANGLE,DEMANGLE}() macros
- libio: Add terminating NUL when the first character is EOF in getdelim [BZ #28038]
- elf: Report when found libraries are rejected [BZ #25669]
- malloc: Do not call madvise if oldsize >= THP size
- malloc: Improve mmap interface
- nss: use C locale for parsing nsswitch.conf (bug 33519)
- x86: Use typeof_member style in RSEQ area access expressions
- x86: Simplify RSEQ area access expressions
- x86: Simplify stack and pointer guard macros
- x86: Simplify TCB access expressions
- x86: Detect Intel Nova Lake Processor
- x86: Detect Intel Wildcat Lake Processor
- ppc64le: Restore optimized strncmp for power10
- ppc64le: Restore optimized strcmp for power10
- math: Optimize flt-32 remainder implementation
- math: Optimize dbl-64 remainder implementation
- malloc: Cleanup macros, asserts and sysmalloc_mmap_fallback
- shm-directory: Truncated struct member name length
- Add once_flag, ONCE_FLAG_INIT and call_once to stdlib.h for C23
- Implement C23 memset_explicit (bug 32378)
- AArch64: Implement AdvSIMD and SVE log10p1(f) routines
- AArch64: Implement AdvSIMD and SVE log2p1(f) routines
- x86: Restore "*&" GCC asm memory operand workaround to installed fpu-control.h
- benchtests: Add workload for tgammaf-inputs
- assert: Refactor assert/assert_perror
- nptl: Fix MADV_GUARD_INSTALL logic for thread without guard page (BZ 33356)
- x86_64: Fix number of operands mismatch for vdivss
- x86: Use "%v" to emit VEX encoded instructions for AVX targets
- x86: Remove obsolete "*&" GCC asm memory operand workaround
- malloc: Remove dumped heap support
- AArch64: Update math-vector-fortran.h
- malloc: Hoist common unlock out of if-else control block
- x86: Don't use asm statement for trunc/truncf
- i686: Compile .op files and gmon tests with -mfentry
- i386: Use __seg_gs qualifier to cast access to TCB in THREAD_GSCOPE_RESET_FLAG()
- x86_64: Use __seg_fs qualifier to cast access to TCB in THREAD_GSCOPE_RESET_FLAG()
- nss: Group merge does not react to ERANGE during merge (bug 33361)
- math: Remove clz_uint64/ctz_uint64 and use stdbit.h
- math: Split erf and erfc
- math: Use internal fesetround alias on fma
- math: Use internal fetestexcept alias on fma
- math: Add fetestexcept internal alias
- math: Use internal feholdexcept alias on fma
- math: Use internal feupdateenv alias on fma
- math: Use internal feholdexcept alias on fma
- math: Add feclearexcept internal alias
- Update to Unicode 17.0.0 [BZ #33289]
- AArch64: add optimised strspn/strcspn
- i386: Use __seg_gs qualifiers in {STACK, POINTER}_CHK_GUARD macros
- x86_64: Use __seg_fs qualifiers in {STACK, POINTER}_CHK_GUARD macros
- x86: Remove x86 version of thread_pointer.h
- x86: Remove stale __GNUC_PREREQ (11, 1) test from __thread_pointer()
- malloc: Cleanup libc_realloc
- malloc: check "negative" tcache_key values by hand
- x86: Define atomic_compare_and_exchange_{val, bool}_acq using __atomic_compare_exchange_n
- x86: Define atomic_exchange_acq using __atomic_exchange_n
- x86: Define atomic_full_barrier using __sync_synchronize
- x86: Remove catomic_* locking primitives
- atomic: Switch atomic.h to builtin atomics
- atomic: Switch power to builtin atomics
- atomic: Use builtin atomics with USE_ATOMIC_COMPILER_BUILTINS
- x86: Include <bits/stdlib-bsearch.h> in dl-cacheinfo.h
- Linux: Add missing si_code constants from Linux kernel
- Remove futex_supports_pshared
- misc: Add support for Linux uio.h RWF_DONTCACHE flag
- malloc: Fix Os build on some ABIs

* Mon Sep 08 2025 Frédéric Bérat <fberat@redhat.com> - 2.42.9000-5
- Auto-sync with upstream branch master,
  commit b173557da978a04ac3bdfc0bd3b0e7ac583b44d5:
- libio: Define AT_RENAME_* with the same tokens as Linux
- testsuite: Update tests for 'xfclose' use
- testsuite: Update tests for 'xfmemopen' use
- support: Implement 'xfmemopen' for seamless 'fmemopen' use
- x86_64: Unconditionally run test elf/check-dt-x86-64-plt
- Fix sysdeps/mips/dl-machine-reject-phdr.h build with GCC 16
- AArch64: Implement exp2m1 and exp10m1 routines
- Tests: Create files with mode 0666, not 0777 (bug 33171)
- nptl: Fix "Arch-sepecific" typo in comment


* Mon Sep 01 2025 Florian Weimer <fweimer@redhat.com> - 2.42.9000-4
- Auto-sync with upstream branch master,
  commit 0c6cb5285bc90b35dfdb476f47fe9bad721abf8b:
- nptl: Provide __pthread_rwlock_unlock compat symbol for versions before 2.43
- nptl: Drop IS_IN (libpthread) around hidden_proto (__pthread_rwlock_unlock)
- login: fix ut_line comparison logic
- malloc: add tst-mxfast to hugetlb exclusion list
- x86: Use flag output operands for inline asm in atomic-machine.h
- x32: Fix, optimize and cleanup RSEQ_* accessors
- x86/configure: Improve portability of isa level check
- elf: early conversion of elf p_flags to mprotect flags
- malloc: Support hugepages in mremap_chunk
- malloc: Change mmap chunk layout
- added benchmark inputs for rsqrtf and rsqrt
- add missing benchmark files for several C23 binary64 functions
- manual: Refer to libc-alpha instead of a dead mailing list.

* Tue Aug 26 2025 DJ Delorie <dj@redhat.com> - 2.42.9000-3
- Auto-sync with upstream branch master,
  commit 027505a07b2fdef09749300b531623b12f4d5afe.
- Don't pass -c to LIBC_TRY_TEST_CC_OPTION
- Remove test-have-mamx-tile from Makefile.in
- Don't use -Wfree-labels/-Wmissing-parameter-name if unsupported
- Undef __INT64_C/__UINT64_C for glibc build and test
- Revert "Don't use -Wfree-labels/-Wmissing-parameter-name if unsupported"
- Don't use -Wfree-labels/-Wmissing-parameter-name if unsupported
- x86: Set have-protected-data to no if unsupported
- stdio-common: Convert macros across scanf input specifier tests
- stdio-common: Adjust header inclusion in scanf input specifier tests
- stdio-common: Include correct skeleton in scanf input specifier tests
- stdio-common: Fix NaN input data for scanf input specifier tests [BZ #32857]
- stdio-common: Fix bad NaN crash in scanf input specifier tests [BZ #32857]
- stdio-common: Fix a crash in scanf input specifier tests [BZ #32857]
- stdio-common: Fix error reporting in scanf input specifier tests
- stdio-common: Reject insufficient character data in scanf [BZ #12701]
- Disable -Wimplicit-fallthrough when clang is in use
- libio: Properly link in libio functions in static binaries
- x86_64: Use __seg_fs qualifiers in NPTL accessors
- x86: Remove an extra space before THREAD_SELF
- x86_64: Remove stalled __GNUC_PREREQ (6, 0) test in THREAD_SELF()
- i386: Use __seg_gs qualifiers in NPTL accessors
- i386: Remove stalled __GNUC_PREREQ (6, 0) test in THREAD_SELF()
- i386: Use TESTB instead of TESTL in ____longjmp_chk()
- x86_64: Use TESTB instead of TESTL in CHECK_INVALID_LONGJMP
- AArch64: Fix SVE powf routine [BZ #33299]
- support: Handle FUSE_GETXATTR during FUSE FS mount
- malloc: Fix tst bug in malloc/tst-free-errno-malloc-hugetlb1.
- i386: Also add GLIBC_ABI_GNU2_TLS version [BZ #33129]
- htl: move sem_unlink into libc.
- htl: move sem_{clockwait, timedwait, wait, trywait} into libc.
- htl: move sem_post into libc.
- htl: move sem_open, sem_close into libc.
- htl: move sem_init into libc.
- htl: move sem_getvalue into libc.
- htl: move sem_destroy into libc.
- htl: move __pthread_startup into libc.
- htl: move __pthread_setup into libc.
- htl: move pthread_{join, clockjoin_np, timedjoin_np, tryjoin_np} into libc.
- htl: move pthread_exit into libc.
- htl: move pthread_detach into libc.
- htl: move __pthread_sigstate_init into libc.
- htl: move pthread_mutex_transfer_np into libc.
- htl: move pthread_getattr_np into libc.
- htl: move pthread_testcancel into libc.
- htl: move pthread_kill into libc.
- htl: move pthread_cancel, __pthread_do_cancel into libc.
- htl: move __thread_set_pcsptp into libc.
- htl: move pthread_yield into libc.
- htl: move pthread_getcpuclockid into libc.
- htl: move __pthread_thread_{alloc, start, terminate} into libc.
- htl: move __pthread_stack_alloc into libc.
- htl: move __pthread_init_{specific, static_tls}, __pthread_{alloc}, dealloc} into libc.
- htl: move pthread_get/setconcurrency into libc.
- htl: move pthread_setschedprio into libc.

* Tue Aug 26 2025 Arjun Shankar <arjun@redhat.com> - 2.42.9000-2
- glibc-locale-source: Require gzip to handle compressed charmaps

* Fri Aug 15 2025 Patsy Griffin <pfrankli@redhat.com> - 2.42.9000-1
- Auto-sync with upstream branch master,
  commit 399384e0c8193e31aea014220ccfa24300ae5938.
- x86-64: Add GLIBC_ABI_DT_X86_64_PLT [BZ #33212]
- i386: Add GLIBC_ABI_GNU_TLS version [BZ #33221]
- x86-64: Add GLIBC_ABI_GNU2_TLS version [BZ #33129]
- LoongArch: Fix build failure for loongarch64-linux-gnusf toolchain. [BZ #32776]
- benchtests: Avoid truncation in random memcpy/memset benchmarks
- stdio-common: Fix macro parameter shadowing in scanf input specifier tests
- stdio-common: Add 'f' conversion tests for . scanf input [BZ #12701]
- stdio-common: Add 'e' conversion tests for . scanf input [BZ #12701]
- stdio-common: Add 'a', 'g' conversion tests for 0x. scanf input [BZ #12701]
- stdio-common: Reject significands w/o digits in scanf [BZ #12701]
- stdio-common: Don't read real input beyond the field width in scanf
- malloc: Fix checking for small negative values of tcache_key
- malloc: Make sure tcache_key is odd enough
- localedata: Add en_SE for ISO8601 dates
- malloc: Fix MALLOC_DEBUG
- malloc: Support THP in arenas
- malloc: Remove use of __curbrk
- Filter machine compiler flags into Assembler Flags
- tst-freopen4: Remove temporary directory from warning message
- Revert "tst-freopen4-main.c: Call support_capture_subprocess with chroot"
- iconv: Fix iconv functions not following symlinks [BZ #32339]
- Linux: Add test case for bug 33245
- Use TLS initial-exec model for __libc_tsd_CTYPE_* thread variables [BZ #33234]
- iconv: use bswap_32 instead of __builtin_bswap32
- tst-env-setuid: Delete LD_DEBUG_OUTPUT output
- tst-freopen4-main.c: Call support_capture_subprocess with chroot
- tst-fopen-threaded.c: Delete temporary file
- Delete temporary files in support_subprocess
- Revert "Remove use of __curbrk."
- Revert "Improve MALLOC_DEBUG"
- Revert "Enable THP on arenas"
- Revert "benchtests: Avoid overflow in random memcpy/memset benchmarks"
- Revert "Use _int_free_chunk in tcache_thread_shutdown"
- Revert "Remove dumped heap support"
- Revert "malloc: Cleanup libc_realloc"
- Revert "Change mmap representation"
- Remove use of __curbrk.
- Improve MALLOC_DEBUG
- Enable THP on arenas
- benchtests: Avoid overflow in random memcpy/memset benchmarks
- Use _int_free_chunk in tcache_thread_shutdown
- Remove dumped heap support
- malloc: Cleanup libc_realloc
- Change mmap representation
- manual: Adjust documentation to standardization of select
- manual: Use sys/select.h instead of sys/time.h for select example.
- manual: document getsubopt standardization.
- errlist: add missing entries for MIPS/SPARC
- hurd: support: Fix running SGID tests
- support: Handle COPY_FILE_RANGE events with FUSE
- malloc: Cleanup sysmalloc_mmap
- malloc: Improve checked_request2size
- malloc: Cleanup madvise defines
- benchtests: Cleanup bench-malloc-thread
- malloc: Fix MAX_TCACHE_SMALL_SIZE
- nptl: Fix SYSCALL_CANCEL for return values larger than INT_MAX (BZ 33245)
- i386: Consolidate subdirectory check on elf and csu
- x86-64: Consolidate subdirectory check on elf and csu
- elf: Handle ld.so with LOAD segment gaps in _dl_find_object (bug 31943)
- elf: Extract rtld_setup_phdr function from dl_main
- stdlib: resolve a double lock init issue after fork [BZ #32994]
- Use Linux 6.16, GCC 15, binutils 2.45 in build-many-glibcs.py
- malloc: Enable THP always support on hugetlb tunable
- malloc: Remove redundant NULL check
- replace atan2-inputs with more meaningful inputs
- inet-fortified: fix namespace violation (bug 33227)
- tst-cond23: return EXIT_UNSUPPORTED on missing clock selection
- NEWS: Add 2.43 section
- Bump version to 2.42.9000

* Fri Aug 08 2025 Frédéric Bérat <fberat@redhat.com> - 2.42-3
- Auto-sync with upstream branch release/2.42/master,
  commit c5476b7907d01207ede6bf57b26cef151b601f35:
- hurd: support: Fix running SGID tests
- Revert "tst-freopen4-main.c: Call support_capture_subprocess with chroot"
- tst-env-setuid: Delete LD_DEBUG_OUTPUT output
- tst-freopen4-main.c: Call support_capture_subprocess with chroot
- tst-fopen-threaded.c: Delete temporary file
- Delete temporary files in support_subprocess
- nptl: Fix SYSCALL_CANCEL for return values larger than INT_MAX (BZ 33245)

* Fri Aug 01 2025 Florian Weimer <fweimer@redhat.com> - 2.42-2
- Auto-sync with upstream branch release/2.42/master,
  commit 5e298d2d937b6da06500478be956abeb24357e05:
- elf: Handle ld.so with LOAD segment gaps in _dl_find_object (bug 31943)
- elf: Extract rtld_setup_phdr function from dl_main
- stdlib: resolve a double lock init issue after fork [BZ #32994]

* Wed Jul 30 2025 Florian Weimer <fweimer@redhat.com> - 2.42-1
- Drop 0001-Revert-Linux-Keep-termios-ioctl-constants-strictly-i.patch,
  merged upstream.
- Auto-sync with upstream branch release/2.42/master,
  commit bc13db73937730401d592b33092db6df806d193e:
- inet-fortified: fix namespace violation (bug 33227)
- Bump version number to 2.42
- math: Update auto-libm-tests-in with ldbl-128ibm compoundn/pown failures
- INSTALL: Update newest tested binutils version
- elf: Compile _dl_debug_state separately (bug 33224)
- sframe: Add support for SFRAME_F_FDE_FUNC_START_PCREL flag
- Disable SFrame support by default
- math: xfail some pown and compoundn tests for ibm128-libgcc
- posix: Fix double-free after allocation failure in regcomp (bug 33185)
- Revert "Linux: Keep termios ioctl constants strictly internal"
- termios: manual: document the SPEED_MAX and BAUD_MAX constants
- termios: SPEED_MAX and BAUD_MAX constants
- termios: move the baud_t interface from __USE_MISC to __USE_GNU
- termios: manual: improve the explanation of various tty concepts
- termios: manual: remove duplicate cfgetospeed() definition
- termios: manual: fix typo: tcsettattr -> tcsetattr
- elf: Initialize GLRO (dl_read_only_area) after static dlopen (bug 33139)
- x86-64: Properly compile ISA optimized modf and modff
- x86-64: Compile ISA versions of modf/modff with -fno-stack-protector
- iconv: iconv -o should not create executable files (bug 33164)

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 2.41.9000-24
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Fri Jul 18 2025 Adam Williamson <awilliam@redhat.com> - 2.41.9000-23
- Revert "Linux: Keep termios ioctl constants strictly internal" to fix wine build

* Fri Jul 18 2025 Arjun Shankar <arjun@redhat.com> - 2.41.9000-22
- Build without SFrame stack trace format information

* Thu Jul 17 2025 Arjun Shankar <arjun@redhat.com> - 2.41.9000-21
- Auto-sync with upstream branch master,
  commit 0263528f8dd60cf58976e2d516b7c9edb16ae6f8:
- malloc: fix definition for MAX_TCACHE_SMALL_SIZE
- SFrame: Add tests that uses DWARF backtracer
- configure: Add --enable-sframe option
- elf: Add SFrame stack tracing
- aarch64: Add SFrame support for aarch64 architecture
- x86: Add SFrame support for x86 architecture
- elf: Add SFrame support to _dl_find_object function
- x86_64: Optimize modf/modff for x86_64-v2
- Linux: Keep termios ioctl constants strictly internal
- termios: Move isatty, __isatty_nostatus from io
- termios: Reflow and sort Makefile
- Remove termios2 ioctl defintions from public headers
- elf: Remove now pointless empty ld.so.conf files in single tests
- support: Always run ldconfig in containered tests
- Makefile: Add ld.so.conf with libgcc dir to testroot.pristine
- Makeconfig: Add libgcc directory to rtld-prefix search path
- Mark support for lock elision as deprecated.
- x86: Avoid vector/r16-r31 registers and memcpy/memset in mcount_internal
- fstat: add test and documentation for an edge case.
- fstatat: extend tests and documentation
- elf: Restore support for _r_debug interpositions and copy relocations
- elf: Introduce _dl_debug_change_state
- elf: Introduce separate _r_debug_array variable
- manual: Remove '.info' suffix in manual names passed to @ref [BZ #32962].
- elf: Add DL_ADDRESS_WITHOUT_RELOC [BZ #33088]
- stdlib: Fix __libc_message_impl iovec size (BZ 32947)
- AArch64: Avoid memset ifunc in cpu-features.c [BZ #33112]
- malloc: Cleanup tcache_init()
- malloc: replace instances of __builtin_expect with __glibc_unlikely
- malloc: refactored aligned_OK and misaligned_chunk
- elf: Add missing DSO dependencies for tst-rtld-no-malloc-{audit,preload}
- powerpc: Remove modf optimization
- powerpc: Remove modff optimization
- manual: Add missing free to open_memstream example [BZ #27866]
- Linux: Convert '__close_nocancel_nostatus' to a standalone handler
- Linux: Fix '__close_nocancel_nostatus' clobbering 'errno' [BZ #33035]
- inet: Implement inet_ntoa on top of inet_ntop
- resolv: Optimize inet_ntop
- resolve: Proper indent resolv/inet_ntop.c
- benchtests: Add IPv6 inet_ntop benchmark
- benchtests: Add IPv4 inet_ntop benchmark
- posix: Fix fnmatch build with gcc-16
- powerpc: use .machine power10 in POWER10 assembler sources

* Sun Jun 22 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-20
- Remove glibc-rh2368545.patch, applied upstream.
- Auto-sync with upstream branch master,
  commit b3b0d0308c95d213f019b19c33abf1b06911f528:
- i386: Update ___tls_get_addr to preserve vector registers
- manual: Clarify renameat documentation
- posix: Add nonnull attribute to glob_pattern_p.
- math: Simplify and optimize modf implementation
- math: Simplify and optimize modff implementation
- AArch64: Improve codegen SVE log1p helper
- AArch64: Optimise SVE FP64 Hyperbolics
- AArch64: Optimize SVE exp functions
- Fix termios related targets
- malloc: Cleanup _mid_memalign
- aarch64: simplify calls to __libc_arm_za_disable in assembly
- aarch64: GCS: use internal struct in __alloc_gcs
- powerpc: Remove assembler workarounds
- malloc: Fix tests-malloc-largetcache tests
- Add TCPI_OPT_USEC_TS from Linux 6.14 and TCPI_OPT_TFO_CHILD from 6.15 to netinet/tcp.h.
- linux/termios: regression test for termios speed functions
- include/array_length.h: add array_foreach[_const] macros
- termios: unify the naming of the termios speed fields
- termios: add new baud_t interface, defined to be explicitly numeric
- manual: document all the termios Bxxx constants in the manual
- termios: merge the termios baud definitions
- hurd+generic/termios: make speed_t an unsigned int
- termios: change the generic cfsetspeed() to support arbitrary speeds
- hurd/termios: remove USE_OLD_TTY
- linux: implement arbitrary and split speeds in termios
- linux/termios/powerpc: deal with powerpc-unique ioctl emulation
- linux/ioctls: use <linux/sockios.h> for sockios ioctls
- io: replace local_isatty() with a proper function __isatty_nostatus()
- termios: make __tcsetattr() the internal interface

* Fri Jun 20 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-19
- Remove glibc-fedora-manual-dircategory.patch (#2252409)

* Fri Jun 20 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-18
- Remove glibc-fedora-linux-tcsetattr.patch (#2252406)

* Thu Jun 19 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-17
- langpacks: Use symlinks for LC_NAME, LC_NUMERIC files if possible (RHEL-97433)

* Tue Jun 17 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-16
- Replace glibc-rh2368545.patch with upstream fix under review.
- Auto-sync with upstream branch master,
  commit d1b27eeda3d92f33314e93537437cab11ddf4777:
- malloc: Sort tests-exclude-largetcache in Makefile
- ppc64le: Revert "powerpc: Optimized strcmp for power10" (CVE-2025-5702)
- ppc64le: Revert "powerpc : Add optimized memchr for POWER10" (Bug 33059)
- ppc64le: Revert "powerpc: Fix performance issues of strcmp power10" (CVE-2025-5702)
- ppc64le: Revert "powerpc: Optimized strncmp for power10" (CVE-2025-5745)
- malloc: add testing for large tcache support
- malloc: add tcache support for large chunk caching
- Always check lockf64 return value
- elf: Add optimization barrier for __ehdr_start and _end
- htl: move pthread_key_*, pthread_get/setspecific
- elf: Remove the unused _etext declaration
- io: Mark lockf() __wur [BZ #32800]
- benchtests: Improve modf benchtest
- benchtests: Add modff benchtest
- riscv: Correct __riscv_hwprobe function prototype [BZ #32932]
- resolv: Add test for getaddrinfo returning FQDN in ai_canonname
- aarch64: fix typo in sysdeps/aarch64/Makefile
- Advisory text for CVE-2025-5745
- Advisory text for CVE-2025-5702
- hurd: Make __getrandom_early_init call __mach_init
- x86: Avoid GLRO(dl_x86_cpu_features)
- manual: Add a comparative example of 'clock_nanosleep' use
- AArch64: Fix builderror with GCC 12.1/12.2
- Linux: Drop obsolete kernel support with `if_nameindex' and `if_nametoindex'
- aarch64: add __ifunc_hwcap function to be used in ifunc resolvers
- aarch64: add support for hwcap3,4
- manual: Document futimens and utimensat
- manual: Document unlinkat
- manual: Document renameat
- manual: Document mkdirat
- manual: Document faccessat
- manual: Expand Descriptor-Relative Access section
- Makefile: Avoid $(objpfx)/ in makefiles
- manual: Document error codes missing for 'inet_pton'
- manual: Document error codes missing for 'if_nametoindex'
- manual: Document error codes missing for 'if_indextoname'
- posix: fix building regex when _LIBC isn't defined
- localedata: Use the name North Macedonia.
- malloc: Count tcache entries downwards
- sparc: Fix argument passing to __libc_start_main (BZ 32981)
- localedata: Refer to Eswatini instead of Swaziland.
- sigaction: don't sign-extend sa_flags
- stdio-common: Add nonnull attribute to stdio_ext.h functions.
- elf: Fix UB on _dl_map_object_from_fd
- argp: Fix shift bug
- math: Remove i386 ilogb/ilogbf/llogb/llogbf
- math: Optimize float ilogb/llogb
- math: Remove UB and optimize double ilogbf
- math: Optimize double ilogb/llogb
- math: Remove UB and optimize double ilogb
- manual: Correct return value description of 'clock_nanosleep'
- nss: free dynarray buffer after parsing nsswitch.conf
- manual: Document clock_nanosleep
- manual: Fix invalid 'illegal' usage with 'nanosleep'
- manual: Fix duplicate 'consult' erratum
- localedata: Correct Persian collation rules description
- stdio-common: Correct 'sscanf' test feature wrapper description
- manual: Document error codes missing for 'inet_ntop'
- manual: Document error codes missing for 'socket'
- stdio-common: Consistently use 'num_digits_len' in 'vfscanf'
- Update syscall lists for Linux 6.15
- AArch64: Improve enabling of SVE for libmvec
- AArch64: Improve codegen in SVE log1p
- Use Linux 6.15 in build-many-glibcs.py
- manual: mention PKEY_UNRESTRICTED macro in the manual
- linux: use PKEY_UNRESTRICTED macro in tst-pkey
- misc: add PKEY_UNRESTRICTED macro
- generic: Add missing parameter name to __getrandom_early_init
- hurd: Avoid -Wfree-labels warning in _hurd_intr_rpc_mach_msg
- Update RISC-V relocations
- malloc: Fix malloc init order
- Move C warning flags from +gccwarn to +gccwarn-c
- doc: Add missing space in documentation of __TIMESIZE
- doc: Fix typos in documentation of _TIME_BITS
- Fix comment typo in libc-symbols.h
- Turn on -Wmissing-parameter-name by default if available
- manual: Document getopt_long_only with single letter options (bug 32980)

* Fri May 30 2025 Florian Weimer  <fweimer@redhat.com> - 2.41.9000-15
- malloc: Revert to the glibc-2.41.9000-6.fc43 version (#2368545)

* Mon May 26 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-14
- Remove glibc-configure-disable-libsupport.patch, solved with
  upstream commit be61b9493d38032519e596f282f9695667402c8d
  ("support: Use unwinder in links-dso-program-c only with libgcc_s").
- Fix regression malloc initialization (#2368545)
- Auto-sync with upstream branch master,
  commit 4f4c4fcde76aedc1f5362a51d98ebb57a28fbce9:
- Turn on -Wfree-labels by default if available
- S390: Use cfi_val_offset instead of cfi_escape. 31bit part
- libmvec: Add inputs for asinpi(f), acospi(f), atanpi(f) and atan2pi(f)
- INSTALL: Regenerate with texinfo 7.2
- Fix error reporting (false negatives) in SGID tests
- manual: Use more inclusive language in comments.
- Makerules: Use 'original' instead of 'master' in source.
- gen-libm-test: Use 'original source' instead of 'master' in code.
- nss_test1: Use 'parametrized template' instead of 'master' in comment.
- linknamespace: Use 'ALLOWLIST' instead of 'WHITELIST' in code.
- posix: Use more inclusive language in test data.
- pylintrc: Remove obsolete ignore section and comments.
- support: Pick group in support_capture_subprogram_self_sgid if UID == 0
- ldbl-128: also disable lgammaf128_r builtin when building lgammal_r
- elf: Fix subprocess status handling for tst-dlopen-sgid (bug 32987)
- x86_64: Fix typo in ifunc-impl-list.c.
- elf: Test case for bug 32976 (CVE-2025-4802)
- support: Use const char * argument in support_capture_subprogram_self_sgid
- AArch64: Fix typo in math-vector.h
- Fix typos in ldbl-opt makefile
- AArch64: Cleanup SVE config and defines
- AArch64: Cleanup PAC and BTI
- AArch64: Implement AdvSIMD and SVE atan2pi/f
- AArch64: Implement AdvSIMD and SVE atanpi/f
- AArch64: Implement AdvSIMD and SVE asinpi/f
- AArch64: Implement AdvSIMD and SVE acospi/f
- AArch64: Optimize inverse trig functions
- Document CVE-2025-4802.
- ctype: Fallback initialization of TLS using relocations (bug 19341, bug 32483)
- Use proper extern declaration for _nl_C_LC_CTYPE_{class,toupper,tolower}
- Optimize __libc_tsd_* thread variable access
- Remove <libc-tsd.h>
- manual: add sched_getcpu()
- manual: Clarifications for listing directories
- manual: add remaining CPU_* macros
- powerpc: Remove check for -mabi=ibmlongdouble
- aarch64: update tests for SME
- aarch64: Disable ZA state of SME in setjmp and sigsetjmp
- benchtest: malloc tcache hotpath benchtest
- Implement C23 rootn.
- malloc: Improve performance of __libc_calloc
- S390: Use cfi_val_offset instead of cfi_escape.
- powerpc64le: Remove configure check for objcopy >= 2.26.
- Raise the minimum binutils version to 2.39

* Tue May 13 2025 DJ Delorie <dj@redhat.com> - 2.41.9000-13
- Auto-sync with upstream branch master,
  commit ad966bc4efd9e69cbbda2073121cc68f1deb9588.
- added benchtest inputs for log2l
- added benchtest inputs for expl
- aarch64: fix unwinding in longjmp
- added benchtest inputs for powl
- added benchtest inputs for fmal
- manual: fix typo for sched_[sg]etattr
- malloc: Improve malloc initialization
- Document all CLOCK_* values
- malloc: Improved double free detection in the tcache
- Correct spelling mistake in test file
- hurd: Make rename refuse trailing slashes [BZ #32570]
- Implement C23 compoundn
- hurd: Fix tst-stack2 test build on Hurd
- nss: remove undefined behavior and optimize getaddrinfo
- powerpc: Remove POWER7 strncasecmp optimization
- manual: add more pthread functions
- S390: Add new s390 platform z17.
- Correct test descriptors in libm-test-pown.inc
- malloc: Inline tcache_try_malloc

* Thu May 01 2025 Patsy Griffin <patsy@redhat.com> - 2.41.9000-12
- Auto-sync with upstream branch master,
  commit 84977600dace5a7cfcb0918e6757939fd4969839:
- math: Fix UB on sinpif (BZ 32925)
- math: Fix UB on erfcf (BZ 32924)
- math: Fix UB on cospif (BZ 32923)
- math: Fix UB on cbrtf (BZ 32922)
- math: Fix UB on sinhf (BZ 32921)
- math: Fix UB on logf (BZ 32920)
- math: Fix UB on coshf (BZ 32919)
- math: Fix UB on atanhf (BZ 32918)
- nptl: Fix pthread_getattr_np when modules with execstack are allowed (BZ 32897)
- RISC-V: Use builtin for ffs and ffsll while supported extension available
- stdio: Remove UB on printf_fp
- benchtest: Correct shell script related to bench-malloc-thread

* Fri Apr 25 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-11
- Auto-sync with upstream branch master,
  commit e04afb71771710cdc6025fe95908f5f17de7b72d:
- linux/termio: remove <termio.h> and struct termio
- elf: tst-audit10: split AVX512F code into dedicated functions [BZ #32882]
- Add NT_ARM_GCS and NT_RISCV_TAGGED_ADDR_CTRL from Linux 6.13 to elf.h
- Add AT_* constants from Linux 6.12
- malloc: move tcache_init out of hot tcache paths
- aarch64: Add back non-temporal load/stores from oryon-1's memset
- aarch64: Add back non-temporal load/stores from oryon-1's memcpy
- malloc: Use tailcalls in __libc_free
- malloc: Inline tcache_free
- malloc: Improve free checks
- malloc: Inline _int_free_check
- malloc: Inline _int_free
- malloc: Move mmap code out of __libc_free hotpath
- manual/tunables: fix a trivial typo
- Fix spelling mistake "trucate" -> "truncate"
- Fix spelling mistake "suports" -> "supports"
- Fix spelling mistake "succsefully" -> "successfully"
- manual: Mention POSIX-1.2024 requires time_t to be 64 bit or wider.
- manual: Update standardization of getline and getdelim [BZ #32830]
- libio: Add test case for fflush

* Mon Apr 14 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-10
- Auto-sync with upstream branch master,
  commit 7b47b3dd214c8ff2c699f13efe5533941be53635:
- libio: Synthesize ESPIPE error if lseek returns 0 after reading bytes
- x86: Detect Intel Diamond Rapids
- x86: Handle unknown Intel processor with default tuning
- conform: Add initial support for C23.
- x86: Add ARL/PTL/CWF model detection support
- timezone: Enhance tst-bz28707 diagnostics
- powerpc: Remove relocation cache flush code for power64

* Wed Apr 09 2025 Carlos O'Donell <carlos@redhat.com> - 2.41.9000-9
- Auto-sync with upstream branch master,
  commit 63c99cd50bc9c10f0692f7cb31f4c5f02ff526df:
- math: Fix up THREEp96 constant in expf128 [BZ #32411]
- elf: Extend glibc.rtld.execstack tunable to force executable stack (BZ 32653)
- stdlib: Implement C2Y uabs, ulabs, ullabs and uimaxabs
- stdio-common: In tst-setvbuf2, close helper thread descriptor only if opened
- Remove duplicates from binaries-shared-tests when creating make rules
- x86: Optimize xstate size calculation
- NEWS: update for GCC 12.1 requirement [BZ #32539]

* Thu Apr 03 2025 Arjun Shankar <arjun@redhat.com> - 2.41.9000-8
- Auto-sync with upstream branch master,
  aaf94ec804830e0e273cfb45d54f4a04ab778fe5:
- stdio: fix hurd link for tst-setvbuf2
- stdlib: Fix qsort memory leak if callback throws (BZ 32058)
- sysdeps: powerpc: restore -mlong-double-128 check
- stdio: Add more setvbuf tests
- add ptmx support to test-container
- Update syscall lists for Linux 6.14
- x86: Link tst-gnu2-tls2-x86-noxsave{,c,xsavec} with libpthread
- elf: Fix tst-origin build when toolchain defaults to --as-needed (BZ 32823)
- Raise the minimum GCC version to 12.1 [BZ #32539]
- Fix typo in comment
- manual: tidy the longopt.c example
- manual: Document functions adopted by POSIX.1-2024.
- aarch64: Fix _dl_tlsdesc_dynamic unwind for pac-ret (BZ 32612)
- x86: Use separate variable for TLSDESC XSAVE/XSAVEC state size (bug 32810)
- x86: Skip XSAVE state size reset if ISA level requires XSAVE
- malloc: Improve performance of __libc_malloc
- stdio-common: Reject real data w/o exponent digits in scanf [BZ #12701]
- stdio-common: Reject significand prefixes in scanf [BZ #12701]
- stdio-common: Reject integer prefixes in scanf [BZ #12701]
- stdio-common: Also reject exp char w/o significand in i18n scanf [BZ #13988]
- stdio-common: Add tests for formatted vsscanf input specifiers
- stdio-common: Add tests for formatted vfscanf input specifiers
- stdio-common: Add tests for formatted vscanf input specifiers
- stdio-common: Add tests for formatted sscanf input specifiers
- stdio-common: Add tests for formatted fscanf input specifiers
- stdio-common: Add scanf long double data for Intel/Motorola 80-bit format
- Implement C23 pown
- support: Use unwinder in links-dso-program-c only with libgcc_s
- malloc: Use __always_inline for simple functions
- linux: Fix integer overflow warnings when including <sys/mount.h> [BZ #32708]
- malloc: Use _int_free_chunk for remainders
- Use MPFR 4.2.2 and Linux 6.14 in build-many-glibcs.py
- stdio-common: Add scanf long double data for IBM 128-bit format
- stdio-common: Add scanf long double data for IEEE 754 binary64 format
- stdio-common: Add scanf long double data for IEEE 754 binary128 format
- stdio-common: Add scanf double data for IEEE 754 binary64 format
- stdio-common: Add scanf float data for IEEE 754 binary32 format
- stdio-common: Add scanf integer data for LP64 targets
- stdio-common: Add scanf integer data for ILP32 targets
- stdio-common: Add tests for formatted scanf input specifiers

* Tue Apr 01 2025 Andrea Bolognani <abologna@redhat.com> - 2.41.9000-7
- Update riscv64 handling (thanks David Abdurachmanov)

* Tue Mar 25 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-6
- Add glibc-configure-disable-libsupport.patch and --disable-support
  to work around missing libgcc_s.so.1 in glibc32 build.
- Auto-sync with upstream branch master,
  commit 0544df4f4a9c6ce72de589e95f5bdadce8f103d0:
- mach: Use the host_get_time64 to replace the deprecated host_get_time for CLOCK_REALTIME when it's available
- aio_suspend64: Fix clock discrepancy [BZ #32795]
- Add _FORTIFY_SOURCE support for inet_pton
- Prepare inet_pton to be fortified
- Update kernel version to 6.13 in header constant tests
- support: Link links-dso-program-c with libgcc_s only if available
- elf: Use +nolink-deps to add make-only dependency for tst-origin
- Makeconfig: Support $(+nolink-deps) in link flags
- debug: Improve '%n' fortify detection (BZ 30932)
- Remove eloop-threshold.h
- malloc: missing initialization of tcache in _mid_memalign
- support: Link links-dso-program-c against libgcc_s
- Add _FORTIFY_SOURCE support for inet_ntop
- Add missing guards in include/arpa/inet.h
- Prepare inet_ntop to be fortified

* Thu Mar 20 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-5
- Auto-sync with upstream branch master,
  commit c5113a838b28a8894da19794ca7a69c5ace959a3:
- add inputs giving large errors for rsqrt
- malloc: Improve csize2tidx
- elf: Fix tst-origin make rules
- AArch64: Optimize algorithm in users of SVE expf helper
- malloc: Improve arena_for_chunk()
- benchtests: Increase iterations of bench-malloc-simple
- elf: Fix tst-origin make rules
- htl: Make pthread_setcanceltype / state a cancellation point

* Fri Mar 14 2025 Florian Weimer <fweimer@redhat.com> - 2.41.9000-4
- Auto-sync with upstream branch master,
  commit 10af00f7a135c85796a9c4c75228358b8898da5c:
- tst-fopen-threaded: Only check EOF for failing read
- Implement C23 powr
- x86_64: Add atanh with FMA
- elf: Canonicalize $ORIGIN in an explicit ld.so invocation [BZ 25263]
- x86_64: Add sinh with FMA
- benchtests: Remove wrong snippet from 360cce0b06
- x86_64: Add tanh with FMA
- nptl: Check if thread is already terminated in sigcancel_handler (BZ 32782)
- nptl: PTHREAD_COND_INITIALIZER compatibility with pre-2.41 versions (bug 32786)
- getaddrinfo.c: support MPTCP (BZ #29609)
- math: Refactor how to use libm-test-ulps
- Update syscall lists for Linux 6.13
- Makefile: Clean up pthread_atfork integration
- nptl: Include <stdbool.h> in tst-pthread_gettid_np.c
- Linux: Add new test misc/tst-sched_setattr-thread
- Linux: Remove attribute access from sched_getattr (bug 32781)
- Linux: Add the pthread_gettid_np function (bug 27880)
- elf: Test dlopen (NULL, RTLD_LAZY) from an ELF constructor
- s390x: Regenerate ULPs.
- math: Remove an extra semicolon in math function declarations
- nptl: extend test coverage for sched_yield
- posix: Move environ helper variables next to environ definition (bug 32541)
- Implement C23 rsqrt

* Fri Mar 07 2025 Carlos O'Donell <carlos@redhat.com> - 2.41.9000-3
- Auto-sync with upstream branch master,
  commit ee3b1d15da412be19583085f81c220653b270c1f:
- Use binutils 2.44 branch and Linux 6.13 in build-many-glibcs.py
- elf: Fix handling of symbol versions which hash to zero (bug 29190)
- configure: Fix spelling of -Wl,--no-error-execstack option
- manual: Mark perror as MT-unsafe and update check-safety.sh
- elf: Check if __attribute__ ((aligned (65536))) is supported
- htl: Make __pthread_create_internal directly call __pthread_sigmask
- htl: Make __pthread_sigmask directly call __sigthreadmask
- hurd: Consolidate signal mask change
- static-pie: Skip the empty PT_LOAD segment at offset 0 [BZ #32763]
- sysdeps: linux: Add BTRFS_SUPER_MAGIC to pathconf
- linux: Prefix AT_HWCAP with 0x on LD_SHOW_AUXV
- Remove dl-procinfo.h
- powerpc: Remove unused dl-procinfo.h
- powerpc: Move cache geometry information to ld diagnostics
- powerpc: Move AT_HWCAP descriptions to ld diagnostics
- benchtests: Add random strlen benchmark
- benchtests: Improve large memcpy/memset benchmarks
- manual: Explain sched_yield semantics with different schedulers
- Pass -Wl,--no-error-execstack for tests where -Wl,-z,execstack is used [PR32717]
- malloc: Add integrity check to largebin nextsizes
- libio: Clean up fputc/putc comments
- htl: move pthread_once into libc
- Remove unused dl-procinfo.h
- LoongArch: Optimize f{max,min}imum_mag_num{,f}
- LoongArch: Optimize f{max,min}imum_num{,f}
- LoongArch: Optimize f{max,min}imum_mag{,f}
- LoongArch: Optimize f{max,min}imum{,f}
- AArch64: Use prefer_sve_ifuncs for SVE memset
- sysdeps/ieee754: Fix remainder sign of zero for FE_DOWNWARD (BZ #32711)
- math: Add optimization barrier to ensure a1 + u.d is not reused [BZ #30664]
- RISC-V: Fix IFUNC resolver cannot access gp pointer

* Tue Feb 25 2025 Arjun Shankar <arjun@redhat.com> - 2.41.9000-2
- Auto-sync with upstream branch master,
  commit 935563754bb5e1f16b9edb392d6c80c6827ddfca:
- AArch64: Remove LP64 and ILP32 ifdefs
- AArch64: Simplify lrint
- AArch64: Remove AARCH64_R macro
- AArch64: Cleanup pointer mangling
- AArch64: Remove PTR_REG defines
- AArch64: Remove PTR_ARG/SIZE_ARG defines
- stdlib: Add single-threaded fast path to rand()
- Increase the amount of data tested in stdio-common/tst-fwrite-pipe.c
- posix: Rewrite cpuset tests
- support: Add support_next_to_fault_before support function
- math: Fix `unknown type name '__float128'` for clang 3.4 to 3.8.1 (bug 32694)
- nptl: clear the whole rseq area before registration
- aarch64: Add GCS test with signal handler
- aarch64: Add GCS tests for dlopen
- aarch64: Add GCS tests for transitive dependencies
- aarch64: Add tests for Guarded Control Stack
- aarch64: Add configure checks for GCS support

* Thu Feb 20 2025 Carlos O'Donell <carlos@redhat.com> - 2.41.9000-1
- Auto-sync with upstream branch master,
  commit 6d24313e4a4098f7c469e119784bfbbfdb1ec749.
- manual: Mark setlogmask as AS-unsafe and AC-unsafe.
- AArch64: Add SVE memset
- x86 (__HAVE_FLOAT128): Defined to 0 for Intel SYCL compiler [BZ #32723]
- manual: Document setlogmask as MT-safe.
- math: Consolidate acosf and asinf internal tables
- math: Consolidate acospif and asinpif internal tables
- math: Consolidate cospif and sinpif internal tables
- htl: don't export __pthread_default_rwlockattr anymore.
- htl: move pthread_rwlock_init into libc.
- htl: move pthread_rwlock_destroy into libc.
- htl: move pthread_rwlock_{rdlock, timedrdlock, timedwrlock, wrlock, clockrdlock, clockwrlock} into libc.
- htl: move pthread_rwlock_unlock into libc.
- htl: move pthread_rwlock_tryrdlock, pthread_rwlock_trywrlock into libc.
- htl: move pthread_rwlockattr_getpshared, pthread_rwlockattr_setpshared into libc.
- htl: move pthread_rwlockattr_destroy into libc.
- htl: move pthread_rwlockattr_init into libc.
- htl: move __pthread_default_rwlockattr into libc.
- Fix tst-aarch64-pkey to handle ENOSPC as not supported
- Increase the amount of data tested in stdio-common/tst-fwrite-bz29459.c
- elf: Keep using minimal malloc after early DTV resize (bug 32412)
- libio: Initialize _total_written for all kinds of streams
- malloc: Add size check when moving fastbin->tcache
- nss: Improve network number parsers (bz 32573, 32575)
- nptl: Remove unused __g_refs comment.
- advisories: Fix up GLIBC-SA-2025-0001
- AArch64: Improve codegen for SVE powf
- AArch64: Improve codegen for SVE pow
- AArch64: Improve codegen for SVE erfcf
- Aarch64: Improve codegen in SVE exp and users, and update expf_inline
- Aarch64: Improve codegen in SVE asinh
- math: Improve layout of exp/exp10 data
- assert: Add test for CVE-2025-0395
- math: Consolidate coshf and sinhf internal tables
- math: Consolidate acoshf and asinhf internal tables
- math: Use tanpif from CORE-MATH
- math: Use sinpif from CORE-MATH
- math: Use cospif from CORE-MATH
- math: Use atanpif from CORE-MATH
- math: Use atan2pif from CORE-MATH
- math: Use asinpif from CORE-MATH
- math: Use acospif from CORE-MATH
- benchtests: Add tanpif
- benchtests: Add sinpif
- benchtests: Add cospif
- benchtests: Add atanpif
- benchtests: Add atan2pif
- benchtests: Add asinpif
- benchtests: Add acospif
- hurd: Replace char foo[1024] with string_t
- hurd: Drop useless buffer initialization in ttyname*
- mig_strncpy: ensure destination string is null terminated
- htl: stop exporting __pthread_default_barrierattr.
- htl: move pthread_barrier_wait into libc.
- htl: move pthread_barrier_init into libc.
- htl: move pthread_barrier_destroy into libc.
- htl: move pthread_barrierattr_getpshared, pthread_barrierattr_setpshared into libc.
- htl: move pthread_barrierattr_init into libc.
- htl: move pthread_barrierattr_destroy into libc.
- htl: move __pthread_default_barrierattr into libc.
- manual: Update signal descriptions
- libio: Replace __LP64__ with __WORDSIZE
- powerpc64le: Also avoid IFUNC for __mempcpy
- elf: Build dl-tls.o with early startup symbol redirections
- manual: make @manpageurl more specific to each output
- math: Fix tanf for some inputs (BZ 32630)
- elf: Use _dl_find_object instead of _dl_find_dso_for_object in dlopen
- elf: Add fast path to dlopen for fully-opened maps
- elf: Determine the caller link map in _dl_open
- elf: Merge __dl_libc_freemem into __rtld_libc_freeres
- elf: Add l_soname accessor function for DT_SONAME values
- elf: Split _dl_lookup_map, _dl_map_new_object from _dl_map_object
- hurd: Use the new __proc_reauthenticate_complete protocol
- elf: Do not add a copy of _dl_find_object to libc.so
- htl: move pthread_setcancelstate into libc.
- math: Fix sinhf for some inputs (BZ 32627)
- math: Fix log10p1f internal table value (BZ 32626)
- manual: Safety annotations for timespec_get and timespec_getres
- sh: Fix tst-guard1 build
- manual: Add links to POSIX Semaphores man-pages documentation
- manual: Consolidate POSIX Semaphores docs in Threads chapter
- ld.so: Decorate BSS mappings
- nptl: Add support for setup guard pages with MADV_GUARD_INSTALL
- nptl: Correct stack size attribute when stack grows up [BZ #32574]
- manual: Update compatibility note on flushing of line-oriented files
- htl: move pthread_setcanceltype into libc.
- htl: move pthread_mutex_consistent, pthread_mutex_consistent_np into libc.
- htl: move pthread_mutex_destroy into libc.
- htl: move pthread_mutex_getprioceiling, pthread_mutex_setprioceiling into libc
- htl: move pthread_mutex_{lock, unlock, trylock, timedlock, clocklock}
- htl: move pthread_mutex_init into libc.
- htl: remove leftover for pthread_mutexattr_settype
- Add test of input file flushing / offset issues
- Fix fflush handling for mmap files after ungetc (bug 32535)
- Fix fseek handling for mmap files after ungetc or fflush (bug 32529)
- Make fflush (NULL) flush input files (bug 32369)
- Make fclose seek input file to right offset (bug 12724)
- Fix fflush after ungetc on input file (bug 5994)
- libio: Add a new fwrite test that evaluates partial writes
- libio: Start to return errors when flushing fwrite's buffer [BZ #29459]
- Add new tests for fopen
- Increase version to 2.41.9000, add new section to NEWS
- Create ChangeLog.old/ChangeLog.30
- Bump version to 2.41
