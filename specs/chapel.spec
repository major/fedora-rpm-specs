%global forgeurl https://github.com/chapel-lang/chapel
Version:        2.10.0
%global shortversion 2.10
%global llvm_libdir %{_libdir}/llvm22
%global chpl_env \
  CHPL_HOST_COMPILER=gnu \
  CHPL_TARGET_COMPILER=gnu \
  CHPL_TARGET_CPU=unknown \
  CHPL_LOCALE_MODEL=flat \
  CHPL_TASKS=fifo \
  CHPL_COMM=none \
  CHPL_TARGET_MEM=cstdlib \
  CHPL_HOST_MEM=cstdlib \
  CHPL_GMP=system \
  CHPL_HWLOC=system \
  CHPL_RE2=bundled \
  CHPL_AUX_FILESYS=none \
  CHPL_LLVM=system \
  CHPL_LLVM_SUPPORT=system \
  CHPL_UNWIND=system \
  CHPL_LIB_PIC=pic
%forgemeta

Name:           chapel
Release:        %{autorelease}
Summary:        A Productive Parallel Programming Language

# Most code is under Apache-2.0
# Files under both Apache-2.0 and MIT:
#  compiler/adt/vec.cpp
#  compiler/backend/beautify.cpp
#  compiler/include/arg.h
#  compiler/include/beautify.h
#  compiler/include/list.h
#  compiler/include/map.h
#  compiler/include/vec.h
#  compiler/main/arg.cpp
# Bison-generated files are licensed GPL-3.0-or-later WITH Bison-exception-2.2:
#  frontend/lib/parsing/bison-chpl-lib.cpp
#  frontend/lib/parsing/bison-chpl-lib.h

License:        Apache-2.0 AND (GPL-3.0-or-later WITH Bison-exception-2.2) AND MIT
URL:            https://chapel-lang.org
Source:         %{forgesource}
# Unsupported architecture
ExcludeArch:    %{ix86}
# qthread: teach common.h about s390x (no fastcontext asm needed;
# Chapel already falls back to system swapcontext on this arch)
Patch0:         qthread-s390x.patch

BuildRequires:  bash
BuildRequires:  patchelf
BuildRequires:  clang22-devel
BuildRequires:  cmake
BuildRequires:  diffutils
BuildRequires:  doxygen
BuildRequires:  gawk
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  gmp-devel
BuildRequires:  hwloc-devel
BuildRequires:  libunwind-devel
BuildRequires:  llvm22-devel
BuildRequires:  m4
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  python3-devel
BuildRequires:  python3dist(argcomplete)
BuildRequires:  python3dist(filelock)
BuildRequires:  python3dist(jinja2)
BuildRequires:  python3dist(junitparser)
BuildRequires:  python3dist(markupsafe)
BuildRequires:  python3dist(pycparser)
BuildRequires:  python3dist(pycparserext)
BuildRequires:  python3dist(pygments)
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pyyaml)
BuildRequires:  python3dist(setuptools)
BuildRequires:  python3dist(urllib3)
BuildRequires:  stb_image-devel >= 2.30^20251025gitf1c79c0-2
BuildRequires:  stb_image_write-devel
BuildRequires:  whereami
BuildRequires:  which

Requires:       clang22-devel
Requires:       gcc
Requires:       gcc-c++
Requires:       gmp-devel
Requires:       hwloc-devel
Requires:       llvm22-devel
Requires:       stb_image-devel
Requires:       stb_image_write-devel
Requires:       whereami

Provides:       bundled(re2)

%description
Chapel is a modern programming language designed for productive parallel
computing at scale. Chapel's design and implementation have been undertaken
with portability in mind, permitting Chapel to run on multicore desktops and
laptops, commodity clusters, and the cloud, in addition to the high-end
supercomputers for which it was originally undertaken.

%prep
%autosetup -p1

# Use package in Fedora
rm modules/packages/ImageHelper/stb/README
rm modules/packages/ImageHelper/stb/stb_image.h
rm modules/packages/ImageHelper/stb/stb_image_write.h
ln -s %{_includedir}/stb/stb_image.h modules/packages/ImageHelper/stb/stb_image.h
ln -s %{_includedir}/stb/stb_image_write.h modules/packages/ImageHelper/stb/stb_image_write.h

# CHPL_COMM=none: gasnet is not yet packaged
# CHPL_RE2=bundled: no system re2 option; Chapel-specific changes
# not pushed upstream

%build
env %{chpl_env} ./configure --prefix=%{_prefix}
env %{chpl_env} %make_build


%install
env %{chpl_env} %make_install
mkdir -p  %{buildroot}%{_libdir}
mv %{buildroot}%{_prefix}/lib/chapel %{buildroot}%{_libdir}/chapel
mkdir -p %{buildroot}%{_libdir}/cmake
mv %{buildroot}%{_prefix}/lib/cmake/chpl %{buildroot}%{_libdir}/cmake/chpl
# Chapel install.sh copies lib/cmake/chpl (incl. bundled re2 install tree)
# into the /usr/lib prefix tree, which the mv above does not relocate
re2inst=%{buildroot}%{_prefix}/lib/chapel/%{shortversion}/third-party/re2/install
rm -rf "$re2inst"/*/lib/pkgconfig
patchelf --set-rpath "%{_libdir}/chapel/%{shortversion}/compiler:%{llvm_libdir}/lib64" %{buildroot}%{_libdir}/chapel/%{shortversion}/compiler/libChplFrontendShared.so
%ifarch ppc64le
re2target=linux_ppc_le64-%{_arch}-native-llvm-pic
patchelf --set-rpath "%{_libdir}/chapel/%{shortversion}/compiler:%{llvm_libdir}/lib64" %{buildroot}%{_libdir}/chapel/%{shortversion}/runtime/lib/compiler/linux_ppc_le64-%{_arch}/libChplFrontendShared.so
%elifarch s390x
re2target=linux32-%{_arch}-native-llvm-pic
patchelf --set-rpath "%{_libdir}/chapel/%{shortversion}/compiler:%{llvm_libdir}/lib64" %{buildroot}%{_libdir}/chapel/%{shortversion}/runtime/lib/compiler/linux32-%{_arch}/libChplFrontendShared.so
%else
re2target=linux64-%{_arch}-native-llvm-pic
patchelf --set-rpath "%{_libdir}/chapel/%{shortversion}/compiler:%{llvm_libdir}/lib64" %{buildroot}%{_libdir}/chapel/%{shortversion}/runtime/lib/compiler/linux64-%{_arch}/libChplFrontendShared.so
%endif
patchelf --set-rpath "%{_libdir}/chapel/%{shortversion}/compiler" %{buildroot}%{_bindir}/chpl
# libchpl.so links re2 statically; re-point its RUNPATH at the installed re2 dir
re2dir=%{_libdir}/chapel/%{shortversion}/third-party/re2/install/${re2target}/lib
find %{buildroot}%{_libdir}/chapel -name 'libchpl.so' -exec patchelf --set-rpath "${re2dir}" {} +

# Remove development files
rm %{buildroot}%{_libdir}/chapel/%{shortversion}/runtime/include/.gitignore
rm %{buildroot}%{_datadir}/chapel/%{shortversion}/make/.gitignore
rm %{buildroot}%{_datadir}/chapel/%{shortversion}/modules/.gitignore
rm %{buildroot}%{_datadir}/chapel/%{shortversion}/third-party/chpl-venv/chpldoc-sphinx-project/.gitignore
rm %{buildroot}%{_datadir}/chapel/%{shortversion}/util/chplenv/.gitignore

# Remove zero-length make include stubs (only needed at build time)
rm -f %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/jemalloc/Makefile.host.include-none \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/jemalloc/Makefile.host.include-system \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/jemalloc/Makefile.target.include-none \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/jemalloc/Makefile.target.include-system \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/mimalloc/Makefile.host.include-none \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/mimalloc/Makefile.host.include-system \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/mimalloc/Makefile.target.include-none \
      %{buildroot}%{_libdir}/chapel/%{shortversion}/third-party/mimalloc/Makefile.target.include-system

# License files already shipped as license files; drop the data-dir copies
rm -f %{buildroot}%{_datadir}/chapel/%{shortversion}/LICENSE \
      %{buildroot}%{_datadir}/chapel/%{shortversion}/LICENSE.chapel

# Install documentation
mkdir -p %{buildroot}%{_docdir}/%{name}
cp -r doc %{buildroot}%{_docdir}/%{name}/
cp CHANGES.md %{buildroot}%{_docdir}/%{name}/


%py3_shebang_fix %{buildroot}%{_datadir}/chapel/%{shortversion}/util/chplenv/chpl_lib_pic.py
%py3_shebang_fix %{buildroot}%{_datadir}/chapel/%{shortversion}/util/chplenv/chpl_mimalloc.py

# Add executable permissions
chmod +x %{buildroot}%{_datadir}/chapel/%{shortversion}/util/chplenv/chpl_lib_pic.py
chmod +x %{buildroot}%{_datadir}/chapel/%{shortversion}/util/chplenv/chpl_mimalloc.py
chmod +x %{buildroot}%{_datadir}/chapel/%{shortversion}/util/config/run-in-venv-common.bash

rm %{buildroot}%{_datadir}/chapel/%{shortversion}/modules/packages/ImageHelper/stb/stb_image.h
rm %{buildroot}%{_datadir}/chapel/%{shortversion}/modules/packages/ImageHelper/stb/stb_image_write.h
ln -s %{_includedir}/stb/stb_image.h \
  %{buildroot}%{_datadir}/chapel/%{shortversion}/modules/packages/ImageHelper/stb/stb_image.h
ln -s %{_includedir}/stb/stb_image_write.h \
  %{buildroot}%{_datadir}/chapel/%{shortversion}/modules/packages/ImageHelper/stb/stb_image_write.h

%check
# On ppc64le and s390x check fails with
# /usr/include/bits/string_fortified.h:29:10: warning: ‘__builtin___memcpy_chk’ specified bound 18446744073709551584 exceeds maximum object size 9223372036854775807 [-Wstringop-overflow=]
%ifnarch s390x ppc64le
env %{chpl_env} \
  LD_LIBRARY_PATH=%{buildroot}/%{_libdir}/chapel/%{shortversion}/compiler/:${LD_LIBRARY_PATH} \
  PATH=%{buildroot}/%{_bindir}:${PATH} \
  make check
%endif

%files
%license LICENSE
%license LICENSE.chapel
%doc %{_docdir}/%{name}
%{_bindir}/chpl
%{_datadir}/chapel/
%{_libdir}/chapel/
%{_libdir}/cmake/chpl

%changelog
%autochangelog 
