Name:           cohomCalg
Version:        0.50
Release:        %autorelease
Summary:        Sheaf cohomologies for line bundles on toric varieties

License:        GPL-3.0-or-later
URL:            https://github.com/BenjaminJurke/cohomCalg
VCS:            git:%{url}.git
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Unbundle polylib
Patch:          %{name}-unbundle-polylib.patch

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(polylibgmp)
BuildRequires:  python3-devel
BuildRequires:  tex(a4.sty)
BuildRequires:  tex(amsmath.sty)
BuildRequires:  tex(amssymb.sty)
BuildRequires:  tex(extdash.sty)
BuildRequires:  tex(fontenc.sty)
BuildRequires:  tex(graphicx.sty)
BuildRequires:  tex(hyperref.sty)
BuildRequires:  tex(hyperxmp.sty)
BuildRequires:  tex(inputenc.sty)
BuildRequires:  tex(mathrsfs.sty)
BuildRequires:  tex(xcolor.sty)
BuildRequires:  texlive-bibtex
BuildRequires:  texlive-dvips
BuildRequires:  texlive-ec
BuildRequires:  texlive-latex
BuildRequires:  texlive-rsfs
BuildRequires:  texlive-txfonts
BuildRequires:  texlive-utopia

%description
This package computes sheaf cohomologies for line bundles on toric varieties.

%package doc
# The content is GPL-3.0-or-later.  The remaining licenses cover the various
# fonts embedded in PDFs.
# AMS: OFL-1.1-RFN
# CM: Knuth-CTAN
# CM-Super: GPL-1.0-or-later
# Txfonts: GPL-1.0-or-later
# Utopia: LicenseRef-Utopia
License:        GPL-3.0-or-later AND OFL-1.1-RFN AND Knuth-CTAN AND GPL-1.0-or-later AND LicenseRef-Utopia
Summary:        Manual for %{name}
BuildArch:      noarch

%description doc
User manual for %{name}.

%prep
%autosetup -p1

%conf
# Remove the prebuilt manual and the bundled polylib
rm -fr manual.pdf source/polylib_mod

# This package needs AT LEAST C++11, but uses an option that limits us to C++11
sed -i 's/-std=gnu++11/-std=gnu++20/' Makefile

%build
# Build the binary
%make_build CFLAGS="%{build_cflags}" CXXFLAGS="%{build_cxxflags}" LDLIBS=-lpolylib64

# Build the manual
cd manual/latex_source
pdflatex -interaction=nonstopmode manual
bibtex manual
pdflatex -interaction=nonstopmode manual
pdflatex -interaction=nonstopmode manual

%install
mkdir -p %{buildroot}%{_bindir}
cp -p bin/cohomcalg %{buildroot}%{_bindir}

%check
make test

%files
%license LICENSE
%doc README.md
%{_bindir}/cohomcalg

%files doc
%doc manual/latex_source/manual.pdf

%changelog
%autochangelog
