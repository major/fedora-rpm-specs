# Warning:
# Anyone editing this spec file please make sure the same spec file
# works on other fedora and epel releases, which are supported by this software.
# No quick Rawhide-only fixes will be allowed.

%if 0%{?el6} || 0%{?el7}
gpaw-1.5 requires numpy 1.9 or newer
%quit
%endif

%if 0%{?el6}
# Error: No Package found for mpich-devel on el6
ExcludeArch: ppc64
%endif

%if 0%{?fedora} >= 38
# openmpi segmentation fault on i686 bug #2142304
ExcludeArch: %{ix86}
%endif

Name:			gpaw
Version:		26.11.0
Release:		1%{?dist}
Summary:		A grid-based real-space PAW method DFT code

# Automatically converted from old format: GPLv3+ - review is highly recommended.
License:		GPL-3.0-or-later
URL:			https://wiki.fysik.dtu.dk/gpaw/
Source0:		https://gitlab.com/%{name}/%{name}/-/archive/%{version}/%{name}-%{version}.tar.gz

# https://pagure.io/releng/issue/12359
BuildRequires:		environment-modules
%if 0%{?fedora} >= 33 || 0%{?rhel} >= 9
BuildRequires:		flexiblas-devel
%else
BuildRequires:		openblas-devel
%endif
BuildRequires:		fftw-devel
BuildRequires:		gcc-c++
BuildRequires:		libxc-devel
BuildRequires:		time
BuildRequires:		which

BuildRequires:		python3-devel
BuildRequires:		python3-pybind11
BuildRequires:		python3-pytest
BuildRequires:		python3-scipy

BuildRequires:		python3-ase
BuildRequires:		%{name}-setups


%generate_buildrequires
cp -f siteconfig_example.py siteconfig.py
sed -i 's/# compiler =.*/compiler = "g++"/' siteconfig.py
sed -i 's/.*mpi =.*/mpi = False/' siteconfig.py
sed -i 's/.*scalapack =.*/scalapack = False/' siteconfig.py
# Disable automatic BLAS and LibXC detection
echo "noblas = False" >> siteconfig.py
echo "nolibxc = False" >> siteconfig.py
# Explicitly enable libraries
echo "libraries += ['flexiblas', 'xc']" >> siteconfig.py
%pyproject_buildrequires


%global desc_base \
GPAW is a density-functional theory (DFT) Python code based\
on the projector-augmented wave (PAW) method and the\
atomic simulation environment (ASE). It uses real-space uniform grids and\
multigrid methods or atom-centered basis-functions.

%global _description\
%{desc_base}

%description %_description

%package common
Summary:		%{name} - common files
Requires:		%{name}-setups
Requires:		which
BuildArch:		noarch

%description common
%{desc_base}

This package contains the common data files.


%package -n python3-%{name}
Summary:		A grid-based real-space PAW method DFT code for Python 3
Requires:		python3-ase
Requires:		python3-scipy
Requires:		%{name}-common = %{version}-%{release}

%description -n python3-%{name}
%{desc_base}

%package -n python3-%{name}-openmpi
Summary:		python3-%{name} - openmpi version
BuildRequires:		openssh-clients
BuildRequires:		openmpi-devel
BuildRequires:		scalapack-openmpi-devel
Requires:		%{name}-common = %{version}-%{release}

%description -n python3-%{name}-openmpi
%{desc_base}

This package contains the openmpi Python 3 version.

%package -n python3-%{name}-mpich
Summary:		python3-%{name} - mpich version
BuildRequires:		mpich-devel
BuildRequires:		scalapack-mpich-devel
Requires:		%{name}-common = %{version}-%{release}

%description -n python3-%{name}-mpich
%{desc_base}

This package contains the mpich Python 3 version.


%prep
%setup -qn %{name}-%{version}

cp -f siteconfig_example.py siteconfig.py

# Relax pybind version
sed -i "s/'pybind11 .*'/'pybind11'/" pyproject.toml

%if 0%{?el10}
# Relax setuptools version to allow EPEL builds
# https://gitlab.com/ase/ase/-/work_items/1726
sed -i "s/'setuptools .*'/'setuptools'/" pyproject.toml
sed -Ei "s/^license = '(.*)'/license = { text = \"\1\" }/" pyproject.toml
sed -i "/^license-files =/d" pyproject.toml
%endif

# Remove dependency on gpaw-data,
# https://gitlab.com/gpaw/gpaw-data would need to be packaged
sed -i  "s|'gpaw-data'||" setup.py
sed -i  "s|'gpaw-data',||" pyproject.toml


%build
%set_build_flags

# To avoid replicated code define a macro
%global dobuild() \
cat siteconfig.py \
unset CC \
(%{pyproject_wheel}) && \
mv build build$MPI_SUFFIX && \
rm -rfv build dist *.dist-info

# use g++
sed -i 's/# compiler =.*/compiler = "g++"/' siteconfig.py

# disable mpi
sed -i 's/.*mpi =.*/mpi = False/' siteconfig.py
# disable scalapack
sed -i 's/.*scalapack =.*/scalapack = False/' siteconfig.py
# enable flexiblas/openblas
%if 0%{?fedora} >= 33 || 0%{?rhel} >= 9
echo "libraries += ['flexiblas']" >> siteconfig.py
%else
echo "libraries += ['openblas']" >> siteconfig.py
%endif
# force compile flagd
echo "extra_compile_args += ['-fPIC', '-std=c++17']" >> siteconfig.py
# specify MPI_INCLUDE (use /usr/include for serial build)
echo "import os" >> siteconfig.py
echo "include_dirs += [os.environ.get('MPI_INCLUDE', '/usr/include')]" >> siteconfig.py

# build serial version
MPI_SUFFIX=_serial PYTHON=python3 %dobuild

# build openmpi version
%{_openmpi_load}
# enable mpi
sed -i 's/.*mpi =.*/mpi = True/' siteconfig.py
# enable scalapack
sed -i 's/.*scalapack =.*/scalapack = True/' siteconfig.py
# force mpic++
sed -i 's/compiler =.*/compiler = "mpic++"/' siteconfig.py
which mpic++
mpic++ --version
mpic++ foo.c --showme
PYTHON=python3 %dobuild
%{_openmpi_unload}

# build mpich version
%{_mpich_load}
# enable mpi
sed -i 's/.*mpi =.*/mpi = True/' siteconfig.py
# enable scalapack
sed -i 's/.*scalapack =.*/scalapack = True/' siteconfig.py
# force mpic++
sed -i 's/compiler =.*/compiler = "mpic++"/' siteconfig.py
which mpic++
mpic++ --version
mpic++ -compile_info
mpic++ -link_info
PYTHON=python3 %dobuild
%{_mpich_unload}


%install

# copy python scripts and modules
# A) bin scripts are generated dynamically by pyproject_install run outside of doinstall
# See https://gitlab.com/gpaw/gpaw/-/work_items/1605#note_3651215279
# B) pyproject_install cannot be placed inside of doinstall due to
# pyproject_extras_subpkg: invalid option -- ','
# error: Unknown option , in pyproject_extras_subpkg(n:i:f:FaA)
%global doinstall() \
mkdir -p $RPM_BUILD_ROOT/$MPI_BIN&& \
cp -av $TMP_BUILDROOT%{_bindir}/* $RPM_BUILD_ROOT/$MPI_BIN/&& \
mkdir -p $RPM_BUILD_ROOT/$MPI_PYTHON3_SITEARCH&& \
cp -av build$MPI_SUFFIX/lib.*/%{name} $RPM_BUILD_ROOT/$MPI_PYTHON3_SITEARCH/&& \
install -p -m 755 build$MPI_SUFFIX/lib.*/*.so $RPM_BUILD_ROOT/$MPI_PYTHON3_SITEARCH/

# install serial version
%global __buildroot_save %{buildroot}
%global buildroot %{_builddir}/tmp-buildroot
rm -rfv %{_builddir}/tmp-buildroot
%{pyproject_install}
%global buildroot %{__buildroot_save}
TMP_BUILDROOT=%{_builddir}/tmp-buildroot PYTHON=python3 MPI_SUFFIX="_serial" MPI_BIN=%{_bindir} MPI_PYTHON3_SITEARCH=%{python3_sitearch} %{doinstall}

# install openmpi version
%{_openmpi_load}
%global __buildroot_save %{buildroot}
%global buildroot %{_builddir}/tmp-buildroot
rm -rfv %{_builddir}/tmp-buildroot
%{pyproject_install}
%global buildroot %{__buildroot_save}
TMP_BUILDROOT=%{_builddir}/tmp-buildroot PYTHON=python3 %{doinstall}
%{_openmpi_unload}

# install mpich version
%{_mpich_load}
%global __buildroot_save %{buildroot}
%global buildroot %{_builddir}/tmp-buildroot
rm -rfv %{_builddir}/tmp-buildroot
%{pyproject_install}
%global buildroot %{__buildroot_save}
TMP_BUILDROOT=%{_builddir}/tmp-buildroot PYTHON=python3 %{doinstall}
%{_mpich_unload}


%check

export NPROC_PARALLEL=2 # or test on 4 cores (scalapack test may need that)
export TIMEOUT_OPTS='--preserve-status --kill-after 10 1800'

# Remove the source directory to avoid duplicate pytest import error
# ImportError while loading conftest '/builddir/build/BUILD/gpaw-26.7.0-build/gpaw-26.7.0/gpaw/test/conftest.py'.
# _pytest.pathlib.ImportPathMismatchError: ('gpaw.test.conftest', '/builddir/build/BUILD/gpaw-26.7.0-build/gpaw-26.7.0/build_openmpi/lib.linux-x86_64-cpython-315/gpaw/test/conftest.py', PosixPath('/builddir/build/BUILD/gpaw-26.7.0-build/gpaw-26.7.0/gpaw/test/conftest.py'))
rm -rfv gpaw

# To avoid replicated code define a macro
# https://gitlab.com/gpaw/gpaw/-/issues/612
%global docheck() \
. /etc/profile.d/gpaw-*.sh&& \
export GPAW_MPI_BACKEND&& \
export PYTHONPATH=$(echo $(pwd)/build$MPI_SUFFIX/lib.*)&& \
export PATH=$RPM_BUILD_ROOT/$MPI_BIN:${PATH}&& \
timeout ${TIMEOUT_OPTS} time $GPAW_EXECUTABLE $(echo $(pwd)/build$MPI_SUFFIX/lib.*)/gpaw 2>&1 | tee gpaw-test${NPROC}$MPI_SUFFIX.log || true

# check serial version
GPAW_MPI_BACKEND=serial MPI_BIN=%{_bindir} MPI_SUFFIX="_serial" PYTHON="python3" GPAW_EXECUTABLE="pytest -m ci -v" NPROC=1 %docheck
PYTHONPATH=$(echo $(pwd)/build_serial/lib.*) PATH=$RPM_BUILD_ROOT%{_bindir}:${PATH} gpaw test

# check openmpi version
%{_openmpi_load}
GPAW_MPI_BACKEND=cgpaw MPI_BIN=$MPI_BIN MPI_SUFFIX=$MPI_SUFFIX PYTHON="python3" GPAW_EXECUTABLE="mpiexec -np ${NPROC_PARALLEL} gpaw python -m pytest -m ci -v" NPROC=${NPROC_PARALLEL} %docheck
PYTHONPATH=$(echo $(pwd)/build$MPI_SUFFIX/lib.*) PATH=$RPM_BUILD_ROOT/$MPI_BIN:${PATH} mpiexec -np ${NPROC_PARALLEL} gpaw test
%{_openmpi_unload}

# check mpich version
%{_mpich_load}
GPAW_MPI_BACKEND=cgpaw MPI_BIN=$MPI_BIN MPI_SUFFIX=$MPI_SUFFIX PYTHON="python3" GPAW_EXECUTABLE="mpiexec -np ${NPROC_PARALLEL} gpaw python -m pytest -m ci -v" NPROC=${NPROC_PARALLEL} %docheck
# Exclude tests on f42 onwards
# Fatal error in internal_Bcast
%ifnarch s390x
PYTHONPATH=$(echo $(pwd)/build$MPI_SUFFIX/lib.*) PATH=$RPM_BUILD_ROOT/$MPI_BIN:${PATH} mpiexec -np ${NPROC_PARALLEL} gpaw test
%endif
%{_mpich_unload}


%files common
%doc LICENSE
%{_bindir}/%{name}*


%files -n python3-%{name}
%exclude %{_bindir}/%{name}*
%{python3_sitearch}/%{name}
%{python3_sitearch}/_%{name}*.so


%files -n python3-%{name}-openmpi
%exclude %{_libdir}/openmpi/bin
%{python3_sitearch}/openmpi/%{name}
%{python3_sitearch}/openmpi/_%{name}*.so


%files -n python3-%{name}-mpich
%exclude %{_libdir}/mpich/bin
%{python3_sitearch}/mpich/%{name}
%{python3_sitearch}/mpich/_%{name}*.so


%changelog
* Fri Dec 04 2026 Marcin Dulak <marcindulak@fedoraproject.org> - 26.11.0-1
- New upstream release
- Provide dummy siteconfig.py to generate_buildrequires so it succeeds

* Tue Oct 27 2026 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 26.7.0-4
- Rebuilt for mpich-5.0.2

* Thu Aug 06 2026 Marcin Dulak <marcindulak@fedoraproject.org> - 26.7.0-3
- Use pyproject_install to create bin scripts

* Wed Jul 22 2026 Python Maint <python-maint@redhat.com> - 26.7.0-2
- Rebuilt for Python 3.15.0b4 ABI change

* Fri Jul 17 2026 Marcin Dulak <marcindulak@fedoraproject.org> - 26.7.0-1
- New upstream release

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 25.7.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Thu Jun 04 2026 Python Maint <python-maint@redhat.com> - 25.7.0-6
- Rebuilt for Python 3.15

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 25.7.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Fri Sep 19 2025 Python Maint <python-maint@redhat.com> - 25.7.0-4
- Rebuilt for Python 3.14.0rc3 bytecode

* Fri Aug 15 2025 Python Maint <python-maint@redhat.com> - 25.7.0-3
- Rebuilt for Python 3.14.0rc2 bytecode

* Tue Aug 12 2025 Marcin Dulak <marcindulak@fedoraproject.org> - 25.7.0-2
- Don't run tests on ppc64le since they fail

* Sun Aug 03 2025 Marcin Dulak <marcindulak@fedoraproject.org> - 25.7.0-1
- New upstream release
- Move away from deprecated setup.py build/install
- Remove temporary python3 top level dir

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 25.1.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 03 2025 Python Maint <python-maint@redhat.com> - 25.1.0-3
- Rebuilt for Python 3.14

* Sat Mar 08 2025 Ralf Corsépius <corsepiu@fedoraproject.org> - 25.1.0-2
- Rebuild for scalapack SONAME change.

* Sat Jan 25 2025 Marcin Dulak <marcindulak@fedoraproject.org> - 25.1.0-1
- New upstream release

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 24.6.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Oct 16 2024 Susi Lehtola <jussilehtola@fedoraproject.org> - 24.6.0-3
- Bump release

* Sun Oct 13 2024 Susi Lehtola <jussilehtola@fedoraproject.org> - 24.6.0-2
- Rebuild against libxc 7 in rawhide and fix BZ#2140559.

* Tue Sep 24 2024 Marcin Dulak <marcindulak@fedoraproject.org> - 24.6.0-1
- New upstream release

* Thu Jul 25 2024 Miroslav Suchý <msuchy@redhat.com> - 24.1.0-4
- convert license to SPDX

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 24.1.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sat Jun 08 2024 Python Maint <python-maint@redhat.com> - 24.1.0-2
- Rebuilt for Python 3.13

* Tue Jan 30 2024 Marcin Dulak <marcindulak@fedoraproject.org> - 24.1.0-1
- New upstream release

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 23.9.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sat Jan 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 23.9.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Nov 03 2023 Marcin Dulak <marcindulak@fedoraproject.org> - 23.9.1-1
- New upstream release

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 23.6.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Wed Jun 28 2023 Python Maint <python-maint@redhat.com> - 23.6.0-2
- Rebuilt for Python 3.12

* Fri Jun 09 2023 Marcin Dulak <marcindulak@fedoraproject.org> - 23.6.0-1
- New upstream release
- Remove references to blacs

* Thu Jan 19 2023 Marcin Dulak <marcindulak@fedoraproject.org> - 22.8.0-5
- Exlude %%{ix86} due to bug #2142304

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 22.8.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Mon Oct 24 2022 Marcin Dulak <marcindulak@fedoraproject.org> - 22.8.0-3
- Rebuild for libxc-6.0.0 on f38

* Wed Oct 12 2022 Marcin Dulak <marcindulak@fedoraproject.org> - 22.8.0-2
- Glob for build/lib platform name https://gitlab.com/gpaw/gpaw/-/issues/612

* Wed Oct 12 2022 Marcin Dulak <marcindulak@fedoraproject.org> - 22.8.0-1
- New upstream release

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 22.1.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Tue Jun 21 2022 Marcin Dulak <marcindulak@fedoraproject.org> - 22.2.0-2
- Rebuild for Python 3.11 on Fedora 37

* Fri Jan 28 2022 Marcin Dulak <marcindulak@fedoraproject.org> - 22.1.0-1
- New upstream release
- Add br fftw-devel

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 21.6.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Tue Aug 03 2021 Marcin Dulak <marcindulak@fedoraproject.org> - 21.6.0-1
- New upstream release

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 21.1.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Fri Jun 04 2021 Python Maint <python-maint@redhat.com> - 21.1.0-2
- Rebuilt for Python 3.10

* Fri May 07 2021 Marcin Dulak <marcindulak@fedoraproject.org> - 21.1.0-1
- New upstream release
- Switch to flexiblas
- Change changelog email

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 20.1.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Thu Sep 10 2020 Marcin Dulak <marcindulak@fedoraproject.org> - 20.1.0-2
- Use timeout to kill hanging tests

* Sun Sep 06 2020 Marcin Dulak <marcindulak@fedoraproject.org> - 20.1.0-1
- New upstream release
- No more gpaw-python binaries
- Instead mpi shared objects and py files are under site-packages/mpi
- Get rid of %%{?_opt_cc_suffix} since mpi modules don't use it for mpi python
- Remove hdf5 dependency
- Copy files instead of python setup.py install
- Add explicit python3-setuptools br
- Print the used siteconfig.py
- Add MPI_INCLUDE to include_dirs (not sure why this is suddenly needed)

* Sat Aug 01 2020 Fedora Release Engineering <releng@fedoraproject.org> - 19.8.1-9
- Second attempt - Rebuilt for
  https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 19.8.1-8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Tue May 26 2020 Miro Hrončok <mhroncok@redhat.com> - 19.8.1-7
- Rebuilt for Python 3.9

* Wed Jan 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 19.8.1-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Sat Dec 14 2019 Jeff Law <law@redhat.com> - 19.8.1-5
- Fix inline vs static inline issue for gcc-10

* Sun Nov 17 2019 Tom Callaway <spot@fedoraproject.org> - 19.8.1-4
- rebuild for scalapack 2.1

* Thu Oct 03 2019 Miro Hrončok <mhroncok@redhat.com> - 19.8.1-3
- Rebuilt for Python 3.8.0rc1 (#1748018)

* Mon Aug 19 2019 Miro Hrončok <mhroncok@redhat.com> - 19.8.1-2
- Rebuilt for Python 3.8

* Thu Aug 15 2019 Marcin Dulak <marcindulak@fedoraproject.org> - 19.8.1-1
- new upstream release

* Thu Jul 25 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.5.2-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Fri May 17 2019 Marcin Dulak <marcindulak@fedoraproject.org> - 1.5.2-1
- explicit mpi related requires on epel7/epel6
- new upstream release
- remove python2 build process

* Wed Mar 27 2019 Miro Hrončok <mhroncok@redhat.com> - 1.4.0-12
- Subpackage python2-gpaw has been removed
  See https://fedoraproject.org/wiki/Changes/Mass_Python_2_Package_Removal

* Sat Mar 16 2019 Orion Poplawski <orion@nwra.com> - 1.4.0-11
- Rebuild for hdf5 1.10.5

* Thu Feb 14 2019 Orion Poplawski <orion@nwra.com> - 1.4.0-10
- Rebuild for openmpi 3.1.3

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-9
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Sun Dec 23 2018 Susi Lehtola <jussilehtola@fedoraproject.org> - 1.4.0-8
- Still a problem for python2 in previous commit.

* Sun Dec 23 2018 Susi Lehtola <jussilehtola@fedoraproject.org> - 1.4.0-7
- Switch to openblas on s390x as well.
- Fix shebangs (BZ #1661785).

* Sun Jul 15 2018 Marcin Dulak <marcindulak@fedoraproject.org> - 1.4.0-6
- explicitly use python3/python2, including gpaw-pythonX

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.4.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Jun 28 2018 Marcin Dulak <marcindulak@fedoraproject.org> - 1.4.0-4
- dummy commit to rebuild with f29-python

* Wed Jun 27 2018 Marcin Dulak <marcindulak@fedoraproject.org> - 1.4.0-3
* patch https://gitlab.com/gpaw/gpaw/issues/147

* Tue Jun 19 2018 Miro Hrončok <mhroncok@redhat.com> - 1.4.0-2
- Rebuilt for Python 3.7

* Fri Jun 08 2018 Marcin Dulak <marcindulak@fedoraproject.org> - 1.4.0-1
- new upstream release
- drop rhel7 support: Numpy 1.9 is required for python-ase
- requires scipy
- no more git commit in tar directory name

* Wed Feb 07 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.2.0-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Mon Oct 23 2017 Susi Lehtola <susi.lehtola@iki.fi> - 1.2.0-6
- Rebuild against libxc 4.

* Sun Aug 20 2017 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 1.2.0-5
- Add Provides for the old name without %%_isa

* Sat Aug 19 2017 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 1.2.0-4
- Python 2 binary package renamed to python2-gpaw
  See https://fedoraproject.org/wiki/FinalizingFedoraSwitchtoPython3

* Wed Aug 02 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.2.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Binutils_Mass_Rebuild

* Wed Jul 26 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.2.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Tue Feb 14 2017 Marcin Dulak <marcindulak@fedoraproject.org> - 1.2.0-1
- gpaw-1.2.0

* Fri Feb 10 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.1.0-29
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Mon Dec 19 2016 Miro Hrončok <mhroncok@redhat.com> - 1.1.0-28
- Rebuild for Python 3.6

* Fri Oct 21 2016 Orion Poplawski <orion@cora.nwra.com> - 1.1.0-27
- Rebuild for openmpi 2.0

* Tue Jul 19 2016 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.1.0-26
- https://fedoraproject.org/wiki/Changes/Automatic_Provides_for_Python_RPM_Packages

* Thu Jul 14 2016 Peter Robinson <pbrobinson@fedoraproject.org> 1.1.0-25
- openblas supported on Power64

* Wed Jul 13 2016 Peter Robinson <pbrobinson@fedoraproject.org> 1.1.0-24
- aarch64 has openblas now
- simplify arch conditionals

* Wed Jul  6 2016 Marcin Dulak <marcindulak@fedoraproject.org> - 1.1.0-23
- gpaw-1.1.0

* Sat Jun 18 2016 Marcin Dulak <marcindulak@fedoraproject.org> - 1.0.0-23
- upstream moved to gitlab, upstream update
- python3 package (bug #1323264)

* Thu Apr 21 2016 Susi Lehtola <jussilehtola@fedoraproject.org> - 0.11.0.13004-22
- Rebuild against libxc 3.0.0.

* Sat Feb 13 2016 Marcin Dulak <marcindulak@fedoraproject.org> - 0.11.0.13004-21
- explicit Requires are needed for scalapack, blacs and hdf5 on el6 (bug #1301922)
- ppc64le needs -std=c99

* Wed Feb 03 2016 Fedora Release Engineering <releng@fedoraproject.org> - 0.11.0.13004-20
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Thu Jan 21 2016 Orion Poplawski <orion@cora.nwra.com> - 0.11.0.13004-19
- Rebuild for hdf5 1.8.16

* Thu Dec 17 2015 Marcin Dulak <marcindulak@fedoraproject.org> - 0.11.0.13004-18
- get rid of old mpich globals

* Mon Dec 14 2015 Yaakov Selkowitz <yselkowi@redhat.com> - 0.11.0.13004-17
- Fix build on aarch64 (#1291383)

* Wed Sep 16 2015 Orion Poplawski <orion@cora.nwra.com> - 0.11.0.13004-16
- Rebuild for openmpi 1.10.0

* Sun Jul 26 2015 Sandro Mani <manisandro@gmail.com> - 0.11.0.13004-15
- Rebuild for RPM MPI Requires Provides Change

* Wed Jul 22 2015 Marcin Dulak <marcindulak@fedoraproject.org> - 0.11.0.13004-14
- upstream update
- files-attr

* Wed Jun 17 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.10.0.11364-13
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Thu May 21 2015 Marcin Dulak <marcindulak@fedoraproject.org> - 0.10.0.11364-12
- mpi versions Require gpaw

* Sun May 17 2015 Orion Poplawski <orion@cora.nwra.com> - 0.10.0.11364-11
- Rebuild for hdf5 1.8.15

* Sun May  3 2015 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 0.10.0.11364-10
- Rebuild for changed mpich

* Wed Jan 07 2015 Orion Poplawski <orion@cora.nwra.com> - 0.10.0.11364-9
- Rebuild for hdf5 1.8.14

* Thu Nov 20 2014 Marcin Dulak <marcindulak@fedoraproject.org> - 0.10.0.11364-8
- new style of linking blacs on EL6
v
* Thu Oct 23 2014 Marcin Dulak <marcindulak@fedoraproject.org> - 0.10.0.11364-7
- mpich version 3 in EL6
- use atlas on aarch64
- ppc64 on EL7

* Sat Aug 16 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.10.0.11364-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_22_Mass_Rebuild

* Sat Jun 07 2014 Marcin Dulak <marcindulak@fedoraproject.org> - 0.10.0.11364-5
- explicit Requires

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 0.10.0.11364-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Thu May 22 2014 Marcin Dulak <marcindulak@fedoraproject.org> 0.10.0.11364-3
- consistent usage of RPM_BUILD_ROOT/RPM_OPT_FLAGS
- hdf5 enabled
- blacs-2.0.2 on fedora >= 21

* Fri May 2 2014 Marcin Dulak <marcindulak@fedoraproject.org> 0.10.0.11364-2
- %%arm and ppc64 added
- more explicit globs in %%files
- gcc BR removed
- permissions of _gpaw.so fixed

* Tue Apr 8 2014 Marcin Dulak <marcindulak@fedoraproject.org> 0.10.0.11364-1
- initial version for Fedora
