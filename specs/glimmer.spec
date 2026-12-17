Name:           glimmer
Version:        3.02b
Release:        %autorelease
Summary:        System for finding genes in microbial DNA

License:        ClArtistic
URL:            http://www.cbcb.umd.edu/software/glimmer
Source0:        http://www.cbcb.umd.edu/software/glimmer/glimmer302b.tar.gz
ExcludeArch:    %{ix86}
BuildRequires:  gcc-c++
BuildRequires:  make
Requires:       elph

%description
Glimmer is a system for finding genes in microbial DNA, especially the genomes
of bacteria, archaea, and viruses. Glimmer (Gene Locator and Interpolated
Markov ModelER) uses interpolated Markov models (IMMs) to identify the coding
regions and distinguish them from noncoding DNA.


%prep
%setup -q -n glimmer3.02
rm -f sample-run/g3-*
# Remove sample-run outputs that are byte-identical to their from-scratch
# counterparts (rpmlint files-duplicated-waste).
rm -f sample-run/iterated.icm sample-run/iterated.longorfs \
      sample-run/iterated.run1.predict sample-run/iterated.train
sed -i "s+/fs/szgenefinding/Glimmer3/bin+%{_libexecdir}/glimmer3+" scripts/g3-*
sed -i "s+/fs/szgenefinding/Glimmer3/scripts+%{_datadir}/glimmer3+" scripts/g3-*
sed -i "s+/nfshomes/adelcher/bin/elph+%{_bindir}/elph+" scripts/g3-*
sed -i "s/@ if/if/" src/c_make.gen


%build
make -C src %{?_smp_mflags} CXXFLAGS="-std=c++14 -fPIE $RPM_OPT_FLAGS" LDFLAGS="-pie"


%check
echo "2 10" | ./bin/test


%install
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT%{_libexecdir}/glimmer3
mkdir -p $RPM_BUILD_ROOT%{_datadir}/glimmer3
mkdir -p $RPM_BUILD_ROOT%{_bindir}
install -m 755 scripts/g3-* $RPM_BUILD_ROOT/%{_bindir}
install -m 755 bin/[a-su-z]* $RPM_BUILD_ROOT/%{_libexecdir}/glimmer3
install -m 755 scripts/*.awk $RPM_BUILD_ROOT/%{_datadir}/glimmer3
ln -s ../libexec/glimmer3/glimmer3 $RPM_BUILD_ROOT/%{_bindir}/glimmer3



%files
%doc LICENSE glim302notes.pdf sample-run
%{_bindir}/g3-from-scratch.csh
%{_bindir}/g3-from-training.csh
%{_bindir}/g3-iterated.csh
%{_bindir}/glimmer3
%{_datadir}/glimmer3/
%{_libexecdir}/glimmer3/


%changelog
%autochangelog
