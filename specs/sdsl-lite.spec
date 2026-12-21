# This packages contains header files only 
%global debug_package %{nil}

%bcond_without check
%bcond_with doc

ExclusiveArch: %{power64} x86_64 aarch64

Name:      sdsl-lite
Summary:   SDSL v3 - Succinct Data Structure Library
Version:   3.0.4
Release:   %autorelease
License:   BSD-3-Clause
URL:       https://github.com/xxsds/%{name}
Source0:   https://github.com/xxsds/%{name}/archive/%{version}/%{name}-%{version}.tar.gz

BuildRequires: gcc, gcc-c++
BuildRequires: cmake
BuildRequires: cereal-devel >= 1.3.2
BuildRequires: gtest-devel >= 1.13.0
BuildRequires: texlive-endnotes

Patch0: %{name}-unbundle_libraries.patch

%description
The Succinct Data Structure Library (SDSL) is a powerful and flexible C++11
library implementing succinct data structures.
In total, the library contains the highlights of 40 research publications.
Succinct data structures can represent an object (such as a bitvector or a tree)
in space close to the information-theoretic lower bound of the object while
supporting operations of the original object efficiently.
The theoretical time complexity of an operation performed on the classical
data structure and the equivalent succinct data structure are
(most of the time) identical.


%package devel
Summary: SDSL v3 - Succinct Data Structure Library
Requires: cmake >= 3.13
Requires: cereal-devel%{?_isa} >= 1.3.2
Obsoletes: %{name}-doc < 0:3.0.3-6

%description devel
Developer files for SDSL 3, in the form for C header files.

%if %{with doc}
%package doc
Summary: SDSL v3 HTML/Latex documentation
BuildRequires: doxygen
BuildArch: noarch

%description doc
SDSL v3 HTML/Latex documentation.
%endif

%prep
%autosetup -n sdsl-lite-%{version} -N

%patch -P 0 -p1 -b .backup

%build
%cmake -DCMAKE_VERBOSE_MAKEFILE:BOOL=TRUE -DCMAKE_BUILD_TYPE:STRING=Release \
       -DSDSL_HEADER_TEST:BOOL=OFF -DGENERATE_DOC:BOOL=OFF -DUSE_LIBCPP:BOOL=OFF -DSDSL_CEREAL=1 \
       -DCMAKE_POLICY_VERSION_MINIMUM=3.5

%cmake_build

%install
mkdir -p %{buildroot}%{_prefix}
cp -a include %{buildroot}%{_prefix}/

rm -f %{buildroot}%{_includedir}/sdsl/.gitignore

%if %{with check}
%check
# Test excluded by upstream
%ctest -- -E 'k2-treap-test_k2-0.1.0.0'
%endif

%if %{with doc}
%files doc
%doc %__cmake_builddir/extras/docs/html
%doc %__cmake_builddir/extras/docs/latex
%endif

%files devel
%license LICENSE
%{_includedir}/sdsl/

%changelog
%autochangelog
