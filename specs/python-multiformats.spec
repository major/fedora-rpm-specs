Name:           python-multiformats
Version:        0.3.1^post4
Release:        %autorelease
Summary:        Python implementation of multiformats protocols

License:        MIT
URL:            https://github.com/hashberg-io/multiformats
Source:         %{pypi_source multiformats 0.3.1.post4}

BuildSystem:    pyproject
BuildOption(install):  -l multiformats
#BuildOption(generate_buildrequires): -x dev,full

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist multiformats-config}
BuildRequires:  %{py3_dist pycryptodomex}


%global _description %{expand:
Multiformats is a compliant implementation of multiformat protocols:
https://multiformats.io/
}

%description %_description

%package -n     python3-multiformats
Summary:        %{summary}

%description -n python3-multiformats %_description

#%%pyproject_extras_subpkg -n python3-multiformats dev,full


%check
# test_03_multihash.py requires blake3, mmh3, pyskein
# skein1024 parametrized cases in test_04 also need pyskein
%pytest test/ --ignore=test/test_03_multihash.py -k "not skein"


%files -n python3-multiformats -f %{pyproject_files}


%changelog
%autochangelog
