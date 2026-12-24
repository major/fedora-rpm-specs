# src/input regression suite, 67 files; run it on demand:
#   rpmbuild --with tests
%bcond tests 0
# libfricas.al, the FriCAS library for Aldor programs; needs aldor, which
# is not in Fedora yet
%bcond aldor 0

# FRICASsys is an SBCL save-lisp-and-die :executable image: the multi-MB Lisp
# core is appended after the ELF, so RPM's strip/debuginfo pass discards it and
# the binary then falls back to the system /usr/lib/sbcl/sbcl.core (silently
# broken when sbcl is installed, hard-failing when it is not).
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}

# private libraries that FRICASsys loads by absolute path
%global __provides_exclude_from ^%{_libdir}/%{name}/.*\\.so$

# configure runs every viewport page under "xvfb-run -a", and Fedora's -a
# hands one display number to pages that start together: they share one
# Xvfb, stack their windows at (0,0) and capture each other into black
# images, and when the first page exits its server goes away under the
# second.  -d lets Xvfb pick a free display itself (-displayfd).  -noreset
# keeps the server from dropping a viewport that is still connecting when
# the previous client of the same page disconnects.
# https://src.fedoraproject.org/rpms/xorg-x11-server/pull-request/33
%global xvfb xvfb-run -d -s '-noreset -screen 0 1024x768x24'

%global fricas_target %{_libdir}/%{name}/target/%{_target_platform}

Name:           fricas
Version:        1.4.0
Release:        3%{?dist}
Summary:        An advanced computer algebra system

# FriCAS is BSD-3-Clause; expps.spad, rec.spad, ssolve.spad and tensor.spad
# are BSD-2-Clause. FRICASsys is an SBCL image and also carries the SBCL
# runtime and core (LicenseRef-Fedora-Public-Domain AND LOOP AND
# BSD-3-Clause).
License:        BSD-3-Clause AND BSD-2-Clause AND LOOP AND LicenseRef-Fedora-Public-Domain
URL:            https://fricas.github.io
Source0:        https://github.com/%{name}/%{name}/archive/%{version}/%{name}-%{version}.tar.gz
# The evaluated demos and tutorials (the gh-pages branch of fricas-notebooks)
# that the HTML documentation links to; each notebook is CC BY-SA 4.0
%global nbcommit 601837f62db60e668b7ff1849701499851757fba
Source1:        https://github.com/%{name}/%{name}-notebooks/archive/%{nbcommit}/%{name}-notebooks-%{sub %{nbcommit} 1 7}.tar.gz

# Bound every sman -paste and retry it from an empty .pht, so a stall costs
# minutes and names the file instead of timing out the builder.  A viewport
# that cannot open its display deadlocks FriCAS instead of failing.
# https://github.com/fricas/fricas/issues/221
Patch0:         fricas-doc-viewport-retry.patch

# the architectures sbcl is built for, without i686 (leaf removal) and
# ppc64le, where SBCL corrupts its heap while building FriCAS:
# https://bugzilla.redhat.com/show_bug.cgi?id=2595375
ExclusiveArch:  x86_64 aarch64 riscv64

BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  sbcl >= 2.6.11
BuildRequires:  gmp-devel
BuildRequires:  emacs-nw
%if %{with aldor}
BuildRequires:  aldor
%endif

# graphics
BuildRequires:  ImageMagick
BuildRequires:  libX11-devel
BuildRequires:  xorg-x11-server-Xvfb
BuildRequires:  pkgconfig(ice)
BuildRequires:  pkgconfig(sm)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xpm)
# FriCAS book, https://fricas.github.io/install.html#latex-optional
BuildRequires:  tex(amsmath.sty)
BuildRequires:  tex(breqn.sty)
BuildRequires:  tex(tensor.sty)
BuildRequires:  tex(mleftright.sty)
BuildRequires:  tex(epsf.sty)
BuildRequires:  tex(verbatim.sty)
BuildRequires:  tex(hyperref.sty)
BuildRequires:  tex(color.sty)
BuildRequires:  tex(listings.sty)
BuildRequires:  tex(makeidx.sty)
BuildRequires:  tex(xparse.sty)
BuildRequires:  tex(tikz.sty)
BuildRequires:  tex(framed.sty)
# book.pdf (src/doc/book.tex, fricasmath.sty)
BuildRequires:  tex(amssymb.sty)
BuildRequires:  tex(fancyhdr.sty)
BuildRequires:  tex(geometry.sty)
# textcomp (TS1) metrics, and Type 1 outlines so that pdftex embeds no
# bitmap fonts and does not need metafont
BuildRequires:  tex(tcrm1000.tfm)
BuildRequires:  texlive-cm-super
BuildRequires:  texlive-dvips
BuildRequires:  texlive-dvipng
BuildRequires:  texlive-epstopdf
# epstopdf converts the book's viewport pictures through gs, and does not
# require it.
BuildRequires:  ghostscript
BuildRequires:  texlive-latex
BuildRequires:  texlive-makeindex
BuildRequires:  texlive-pdftex
# HTML documentation and API reference
BuildRequires:  python3-sphinx

Requires:       %{name}-data = %{version}-%{release}

# HyperDoc asks for -adobe-courier-*--18-* (hyper.h), only the 75dpi set has
# an 18-pixel Courier; the graphics viewers ask for 9x15, 8x13 and 6x10
# (XDefs.h). Without them both fall back to the server's default font.
Recommends:     xorg-x11-fonts-75dpi
Recommends:     xorg-x11-fonts-misc
# gnuDraw writes gnuplot scripts; FriCAS never runs gnuplot itself
Suggests:       gnuplot

%description
FriCAS is an advanced computer algebra system, a fork (2007) of the Axiom
computer algebra system.

This build uses SBCL with GMP integers, and includes HyperDoc and X11
graphics. The Emacs mode and the documentation are in the fricas-emacs and
fricas-doc packages.


%package emacs
Summary:        Emacs mode and efricas for FriCAS
# fricas.el is GPL-2.0-or-later, efricas is BSD-3-Clause
License:        GPL-2.0-or-later AND BSD-3-Clause
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
# typeset output, ")set output tex on": latex, preview.sty and dvipng
Recommends:     texlive-latex
Recommends:     tex(preview.sty)
Recommends:     texlive-dvipng

%description emacs
fricas.el, the Emacs mode for FriCAS sessions, and efricas, which starts
FriCAS inside Emacs.


%if %{with aldor}
%package aldor
Summary:        FriCAS library for Aldor programs (libfricas.al)
# libfricas.al is compiled from FriCAS; the Lisp runtime files include
# code generated from Aldor's libfoam.al
License:        BSD-3-Clause AND Apache-2.0
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       aldor

%description aldor
libfricas.al and its runtime, so that )compile in FriCAS accepts Aldor (.as)
programs that use the FriCAS library through #include "fricas".
%endif


%package data
Summary:        Architecture-independent data for FriCAS
License:        BSD-3-Clause AND BSD-2-Clause
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}

%description data
The SPAD sources of the FriCAS library, the )help files and the HyperDoc
bitmaps.


%package doc
Summary:        FriCAS book and HTML documentation
License:        BSD-3-Clause AND CC-BY-SA-4.0
BuildArch:      noarch
Requires:       mathjax3
# the demos and tutorials are typeset with MathJax 2
Requires:       mathjax

%description doc
The FriCAS book (book.pdf) and the FriCAS web site as local HTML, with the
reference of every domain, category and package, and the evaluated demos
and tutorials (fricas-notebooks).


%prep
%autosetup -p1
# fricas-doc ships the notebooks but not their index.html, which states no
# licence (fricas/fricas-notebooks#2); link the index on the web site.
sed -i 's|<fricas-notebooks/index.html>|<https://fricas.github.io/fricas-notebooks/>|' \
    src/doc/sphinx/source/examples.rst
test -z "$(grep -l '<fricas-notebooks/index.html>' src/doc/sphinx/source/*.rst)"

# configure sets the Emacs directory without an option for it
sed -i 's|^emacsdatadir=.*|emacsdatadir=%{_emacs_sitelispdir}/%{name}|' configure
grep -q '^emacsdatadir=%{_emacs_sitelispdir}/%{name}$' configure


%build
# Old FriCAS C code trips GCC's incompatible-pointer-types, an error by default
# since GCC 14; keep Fedora's hardening flags and only relax that one.
export CFLAGS="%{build_cflags} -Wno-incompatible-pointer-types"
# HyperDoc viewports are enabled and run under xvfb-run automatically by
# configure once it detects xvfb-run (from xorg-x11-server-Xvfb).
%configure --with-lisp="sbcl --control-stack-size 512 --dynamic-space-size 6000" \
           --enable-gmp --with-x \
           %{?with_aldor:--enable-aldor} \
           --enable-algebra-optimization="((speed 3) (safety 1))"
%if %{with aldor}
# configure has recorded CC in the Makefiles. In the environment it would
# make `aldor -fx` (src/aldor builds its `cliques` tool so) call gcc
# directly instead of unicl, without the -std=gnu17 that Aldor's generated
# C needs under GCC's C23 default.
unset CC
%endif
%make_build XVFB="%{xvfb}"

# The book and the HTML site with the API reference. Source links point at
# the %%{version} tag, the book link and MathJax at the installed files.
%make_build -C src/doc stamp-doc XVFB="%{xvfb}" BRANCH=%{version} \
    PACKAGE_BOOK=file://%{_docdir}/%{name}/html/book.pdf \
    SPHINXOPTS="-D mathjax_path=%{_datadir}/javascript/mathjax@3/es5/tex-chtml.js"


%install
%make_install

pushd %{buildroot}%{_emacs_sitelispdir}/%{name}
%{_emacs_bytecompile} fricas-cpl.el fricas.el
popd

# Files that are the same on every architecture go to fricas-data. FriCAS
# looks for them under $FRICAS, so the arch package links them back. The
# viewports and HyperDoc pages stay: the build generates them by running
# FriCAS, and they differ between architectures.
mkdir -p %{buildroot}%{_datadir}/%{name}/share/hypertex
for d in src share/spadhelp share/hypertex/bitmaps; do
    mv %{buildroot}%{fricas_target}/$d %{buildroot}%{_datadir}/%{name}/$d
    ln -sr %{buildroot}%{_datadir}/%{name}/$d %{buildroot}%{fricas_target}/$d
done

mkdir -p %{buildroot}%{_docdir}/%{name}
cp -a src/doc/html %{buildroot}%{_docdir}/%{name}/
rm -f %{buildroot}%{_docdir}/%{name}/html/.buildinfo

# The notebooks where the documentation's relative links expect them. Their
# pages load MathJax, jQuery and require.js from a CDN; nothing on them uses
# the last two, and MathJax 2 comes from the mathjax package.
nb=%{buildroot}%{_docdir}/%{name}/html/fricas-notebooks
mkdir -p $nb
tar -C $nb --strip-components=1 -xzf %{SOURCE1} --wildcards '*.html'
rm $nb/index.html
sed -i -e '\#<script src="https://cdnjs.cloudflare.com/ajax/libs/require.js/#d' \
    -e '\#<script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/#d' \
    -e 's|https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.5/latest.js|%{_datadir}/javascript/mathjax/MathJax.js|' \
    $nb/*.html
test -z "$(grep -l cdnjs $nb/*.html)"
test -f $nb/system-command-set.html


%check
# bin/fricas derives $FRICAS from FRICAS_PREFIX and overrides FRICAS itself
export FRICAS_PREFIX=%{buildroot}%{_prefix} FRICAS_INITFILE=''
fricas_run() { %{buildroot}%{fricas_target}/bin/fricas -nosman; }

# GMP integers and an exact result through the installed image
echo 'factor(2^128+1)' | fricas_run | tee factor.log
grep -q '59649589127497217 5704689200685129054721' factor.log

%if %{with aldor}
# an Aldor program against libfricas.al, the example of install.html
cat > sieve.as <<'EOF'
#include "fricas"
N ==> NonNegativeInteger;
import from Boolean, N, Integer;
sieve(n: N): N == {
    isprime: PrimitiveArray Boolean := new(n+1, true);
    np: N := 0;
    two: N := 2;
    for p in two..n | isprime(p::Integer) repeat {
        np := np + 1;
        for i in two*p..n by p::Integer repeat isprime(i::Integer) := false;
    }
    np
}
EOF
printf ')compile sieve.as\nsieve 100\n' | fricas_run | tee sieve.log
grep -Eq '^ +\([0-9]+\) +25$' sieve.log
%endif

%if %{with tests}
# upstream's own test target, https://fricas.github.io/install.html
# (Makefile.in: check: all-src -> cd src/input; make check), which builds
# the 67 REGRESS0 outputs and runs check_result over them. Serial on
# purpose, src/input has no parallel-safe dependencies.
make check
%endif


%files
%license LICENSE.txt license/LICENSE.AXIOM
%doc ChangeLog README.rst
%{_bindir}/fricas
%{_libdir}/%{name}/
%if %{with aldor}
%exclude %{fricas_target}/aldor
%exclude %{fricas_target}/algebra/libfricas.al
%exclude %{fricas_target}/algebra/fricas.as
%endif

%files emacs
%{_bindir}/efricas
%{_emacs_sitelispdir}/%{name}/

%if %{with aldor}
%files aldor
%{fricas_target}/aldor/
%{fricas_target}/algebra/libfricas.al
%{fricas_target}/algebra/fricas.as
%endif

%files data
%license LICENSE.txt
%{_datadir}/%{name}/

%files doc
%dir %{_docdir}/%{name}
%{_docdir}/%{name}/html/


%changelog
* Tue Dec 22 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 1.4.0-3
- Do not provide the private libspad.so
- Byte-compile the Emacs mode and move it to the Emacs site-lisp directory

* Sun Dec 20 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 1.4.0-2
- Move the SPAD sources, the help files and the HyperDoc bitmaps to a noarch
  fricas-data package

* Wed Dec 09 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 1.4.0-1
- Initial package
