%bcond autoreconf 1

%global upver 0.0.15

Name:           gp2c
Version:        %{gsub %{upver} pl .}
Release:        %autorelease
Summary:        PARI/GP script to C program translator

# The entire source is GPL-2.0-or-later (see README), except:
#   - src/parse.h and src/parse.c are (GPL-3.0-or-later WITH
#     Bison-exception-2.2)
License:        GPL-2.0-or-later AND GPL-3.0-or-later WITH Bison-exception-2.2
# Additionally, some files that belong to the build system and therefore do not
# contribute to the license of the binary RPMs have other licenses:
#
# FSFULLR:
#   - aclocal.m4
# FSFUL AND GPL-2.0-or-later
# (GPL-2.0-or-later is because it is derived from configure.ac)
#   - configure
# X11:
#   - config/install-sh
SourceLicense:  %{license} AND FSFUL AND FSFULLR AND X11
URL:            https://pari.math.u-bordeaux.fr/
VCS:            git:https://pari.math.u-bordeaux.fr/git/gp2c.git
Source0:        %{url}pub/pari/GP2C/gp2c-%{upver}.tar.gz
# For 0.0.15, the signature originally uploaded still used the
# cryptographically weak SHA1 digest. We reported this in
# https://pari.math.u-bordeaux.fr/cgi-bin/bugreport.cgi?bug=2712, and we use an
# updated signature that Bill Allombert attached to the bug report instead.
%global sigfn gp2c-%{upver}.tar.gz.asc
Source1:        %{url}pub/pari/GP2C/gp2c-%{upver}.tar.gz.asc
# Public key attached by Bill Allombert to a discussion of signing in
# https://pari.math.u-bordeaux.fr/cgi-bin/bugreport.cgi?bug=2712.
# Also available from popular keyservers, e.g.:
#
# $ sq inspect gp2c-0.0.15.tar.gz.asc
# gp2c-0.0.15.tar.gz.asc: Detached signature.
#
#    Alleged signer: signer's cert not found
#                    42028EA404A2E9D80AC453148F0E7C2B4522E387
#                    (signature subkey)
#              Note: Signatures have NOT been verified!
# $ sq network keyserver search --output=signing-key.asc \
#       42028EA404A2E9D80AC453148F0E7C2B4522E387
#
# Found 1 certificate related to the query:
#
#  - 42028EA404A2E9D80AC453148F0E7C2B4522E387
#    - Bill Allombert <Bill.Allombert@math.u-bordeaux.fr> (UNAUTHENTICATED)
#    - created 2012-11-21 23:28:22 UTC
#    - found via: hkps://keys.openpgp.org, hkps://keyserver.ubuntu.com,
#      hkps://sks.pod01.fleetstreetops.com
#
# …but we stick with the one uploaded to the bug tracker since we consider it
# to have a stronger chain of trust.
%global pgpbug https://pari.math.u-bordeaux.fr/cgi-bin/bugreport.cgi
Source2:        %{pgpbug}?att=2;bug=2712;filename=signing-key.asc;msg=15#/signing-key.asc

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl

%if %{with autoreconf}
BuildRequires:  autoconf
BuildRequires:  automake
%endif

BuildRequires:  pari-gp
BuildRequires:  pari-devel

BuildRequires:  texlive-cmextra
BuildRequires:  texlive-ec
BuildRequires:  texlive-latex
BuildRequires:  texlive-metafont
BuildRequires:  texlive-mfware

BuildRequires:  openpgpverify

Requires:       gcc
Requires:       pari-devel%{?_isa}

Recommends:     pari-gp

%description
GP2C is a PARI/GP script to C program translator.


%package doc
Summary:        Documentation for gp2c
BuildArch:      noarch

%description    doc
This package contains documentation for GP2C.


%prep
%{openpgpverify} \
    --data=%{SOURCE0} --signature=%{SOURCE1} --keyring=%{SOURCE2}
%autosetup -n gp2c-%{upver}

# Convert to Unicode
iconv --from-code=ISO8859-1 --to-code=UTF-8 ChangeLog > ChangeLog.utf8
touch --reference=ChangeLog ChangeLog.utf8
mv ChangeLog.utf8 ChangeLog

# Regenerate the documentation
rm --verbose doc/*.{dvi,html,pdf}


%conf
%if %{with autoreconf}
autoreconf --force --install --verbose
%endif
%configure --with-paricfg='%{_libdir}/pari/pari.cfg'


%build
%make_build

# Build the documentation
# The makefile does not invoke LaTeX enough times, so do it manually
cd doc
pdflatex -interaction=nonstopmode gp2c.tex
pdflatex -interaction=nonstopmode gp2c.tex
pdflatex -interaction=nonstopmode gp2c.tex
pdflatex -interaction=nonstopmode type.tex
pdflatex -interaction=nonstopmode type.tex
cd -


%install
%make_install

# We will install the files we want with %%doc below
rm --verbose --recursive '%{buildroot}%{_docdir}/gp2c'


%check
%make_build check


%files
%license COPYING
%doc README
%{_bindir}/gp2c
%{_bindir}/gp2c-run
%{_mandir}/man1/gp2c.1*
%{_mandir}/man1/gp2c-run.1*
%{_datadir}/gp2c/


%files doc
%license COPYING
%doc AUTHORS
%doc ChangeLog
%doc BUGS
%doc README
%doc doc/*.pdf
%doc doc/*.png


%changelog
%autochangelog
