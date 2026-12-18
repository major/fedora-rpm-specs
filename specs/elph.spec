Name:           elph
Version:        1.0.1
Release:        %autorelease
Summary:        Tool to find motifs in a set of DNA or protein sequences

License:        ClArtistic
URL:            http://www.cbcb.umd.edu/software/ELPH/
Source0:        ftp://ftp.cbcb.umd.edu/pub/software/elph/ELPH-1.0.1.tar.gz
# Upstream is unmaintained (last release 2006) and has no bug tracker.
Patch:          %{name}-chris.patch
BuildRequires:  gcc-c++
BuildRequires:  make

%description
ELPH is a general-purpose Gibbs sampler for finding motifs in a set of
DNA or protein sequences. The program takes as input a set containing
anywhere from a few dozen to thousands of sequences, and searches
through them for the most common motif, assuming that each sequence
contains one copy of the motif.


%prep
%autosetup -n ELPH -p1
# remove prebuilt binary bundled in the tarball
rm -rf bin


%build
make -C sources %{?_smp_mflags} \
  CFLAGS="$RPM_OPT_FLAGS -fno-exceptions -fno-rtti -D_REENTRANT" \
  LDFLAGS="-pie"


%install
mkdir -p %{buildroot}%{_bindir}
install -m 755 sources/elph %{buildroot}/%{_bindir}


%files
%doc COPYRIGHT LICENSE README Readme.ELPH VERSION
%{_bindir}/elph


%changelog
%autochangelog
