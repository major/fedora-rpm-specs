Name:      percolator
Summary:   Software for postprocessing of shotgun proteomics data
Version:   4.00.1
Release:   %autorelease

## Code under src/ (except RAMP) is licensed under a ASL 2.0 license.
## Code under src/converters/MSToolkit/RAMP is licensed under a LGPLv2+ license.
License:   Apache-2.0 AND LGPL-2.0-or-later
URL:       https://github.com/percolator/percolator
Source0:   https://github.com/percolator/percolator/archive/rel-4-00-01/percolator-rel-4-00-01.tar.gz

BuildRequires: make
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: cmake
BuildRequires: gtest-devel
BuildRequires: python3-devel

Obsoletes: %{name}-data < 0:4.00.1-1
Obsoletes: fido-pi = 0:0

%description
The first step in analyzing an mass spectrometry assay is to match
the harvested spectra against a target database 
using database search engines such as Sequest and Mascot,
a process that renders list of peptide-spectrum matches.
However, it is not trivial to assess the accuracy
of these identifications.
Percolator uses a semi-supervised machine learning to 
discriminate correct from incorrect peptide-spectrum matches,
and calculates accurate statistics such as q-value (FDR)
and posterior error probabilities.

%package static
Summary: percolator static libraries
%description static
This package contains static libraries of %{name}.

%prep
%autosetup -n percolator-rel-4-00-01

## Remove spurious executable permissions
find . -type f -name "*.cpp" -exec chmod 0644 '{}' \;
find . -type f -name "*.h" -exec chmod 0644 '{}' \;
find . -type f -name "*.xx" -exec chmod 0644 '{}' \;
find . -type f -name "*.txt" -exec chmod 0644 '{}' \;

%build
mkdir -p percolator
%cmake -B percolator -S ./ \
 -DCMAKE_COLOR_MAKEFILE:BOOL=ON \
 -DCMAKE_VERBOSE_MAKEFILE=TRUE -DXML_SUPPORT:BOOL=ON \
 -DCMAKE_BUILD_TYPE:STRING=Release -DBUILD_TESTING:BOOL=ON \
 -DCMAKE_SKIP_INSTALL_RPATH:BOOL=YES -DCMAKE_SKIP_RPATH:BOOL=YES \
 -DTARGET_ARCH=%{_arch}

%define _vpath_builddir percolator
%cmake_build

mkdir -p src/fido
%cmake -B src/fido \
 -DCMAKE_COLOR_MAKEFILE:BOOL=ON \
 -DCMAKE_VERBOSE_MAKEFILE=TRUE \
 -DCMAKE_BUILD_TYPE:STRING=Release \
 -DCMAKE_SKIP_INSTALL_RPATH:BOOL=YES -DCMAKE_SKIP_RPATH:BOOL=YES \
 -DTARGET_ARCH=%{_arch} -DBUILD_TESTING:BOOL=ON
 
%define _vpath_builddir src/fido
%cmake_build

mkdir -p src/converters
%cmake -B src/converters \
 -DCMAKE_COLOR_MAKEFILE:BOOL=ON \
 -DCMAKE_VERBOSE_MAKEFILE=TRUE \
 -DCMAKE_BUILD_TYPE:STRING=Release \
 -DPERCOLATOR-CONVERTERS_BINARY_DIR:STATIC=converters \
 -DCMAKE_SKIP_INSTALL_RPATH:BOOL=YES -DCMAKE_SKIP_RPATH:BOOL=YES \
 -DTARGET_ARCH=%{_arch} -DBUILD_TESTING:BOOL=ON

%define _vpath_builddir src/converters
%cmake_build

%install
%define _vpath_builddir percolator
%cmake_install

%define _vpath_builddir src/converters
%cmake_install

## Install static libraries
mkdir -p %{buildroot}%{_libdir}/percolator
for i in `find . -type f \( -name "*.a" \)`; do
 install -pm 755 $i %{buildroot}%{_libdir}/percolator
done

%check
%define _vpath_builddir percolator
# https://github.com/percolator/percolator/issues/354
%ifarch %{ix86}
# nothing
%else
%ctest
%endif

%files
%doc ReadMe.txt src/ChangeLog
%license license.txt
%{_bindir}/percolator
%{_bindir}/qvality

%files static
%doc ReadMe.txt src/ChangeLog
%license license.txt
%{_libdir}/percolator/

%changelog
%autochangelog
