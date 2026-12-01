%global         srcname  asyncssh
%global         desc     Python 3 library for asynchronous client and\
server-side SSH communication. It uses the Python asyncio module and\
implements many SSH protocol features such as the various channels,\
SFTP, SCP, forwarding, session multiplexing over a connection and more.

Name:           python-%{srcname}
Version:        2.24.2
Release:        %autorelease
Summary:        Asynchronous SSH for Python

License:        EPL-2.0 OR GPL-2.0-or-later
URL:            https://github.com/ronf/asyncssh
Source0:        %pypi_source

# OpenSSL 4.0 (and 3.x without the legacy provider) no longer supports
# SHA1 for RSA signing, so skip the ssh-rsa / rsa1024-sha1 signature
# algorithms in the test when the backend cannot do them.
Patch0:         openssl4-sha1.diff
# The exact scp error message for a missing direction argument varies
# between OpenSSH versions, so accept both variants in the test.
Patch1:         scp-message.diff

BuildArch:      noarch
# required by unittests
BuildRequires:  openssh-clients
BuildRequires:  openssl
BuildRequires:  python3-gssapi

# for OpenSSH private key encryption
Suggests:       python3-bcrypt
# for GSSAPI key exchange/authentication
Suggests:       python3-gssapi
# for X.509 certificate authentication
Suggests:       python3-pyOpenSSL
%if 0%{?epel} == 0
# for U2F etc. support
Suggests:       python3-fido2
%endif

%description
%{desc}

%package -n python3-%{srcname}
Summary:        %{summary}
%{?python_provide:%python_provide python3-%{srcname}}

%description -n python3-%{srcname}
%{desc}

%prep
%autosetup -p1 -n %{srcname}-%{version}

# remove superfluous build dependencies
%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency coverage_conditional_plugin:ignore
%pyproject_patch_dependency pytest-cov:ignore
%pyproject_patch_dependency uvloop:ignore
%pyproject_patch_dependency python-pkcs11:ignore
%pyproject_patch_dependency cryptography:drop_upper

# disable optional fido2 dependency on epel,
# since it is currently (?) not available on epel/rhel
%if 0%{?epel} != 0
sed 's@^ *\(fido2\)@# not available on epel/rhel # \1@' pyproject.toml tox.ini -i
%endif


%generate_buildrequires
%pyproject_buildrequires -t

%build
sed -i '1,1s@^#!.*$@#!%{__python3}@' examples/*.py
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l %{srcname}

%check
%{__python3} -m unittest discover -s tests -t . -v

%files -n python3-%{srcname} -f %{pyproject_files}
%license LICENSE COPYRIGHT
%doc README.rst examples

%changelog
%autochangelog
