%bcond tests 1

Name:           tgbot-cpp
Version:        1.14
Release:        %autorelease
Summary:        C++ library for the Telegram Bot API

License:        MIT
URL:            https://github.com/reo7sp/%{name}
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

# Upstream PR #373 (commit 9520759d, fixing #372): add Version.cmake with
# TGBOT_VERSION 1.14 and TGBOT_SOVERSION 2 on target TgBot.
# Drop on the next upstream release after 1.14.
Patch0:         tgbot-cpp-1.14-upstream-soversion.patch

BuildRequires:  boost-devel >= 1.65.1
BuildRequires:  cmake >= 3.16
BuildRequires:  cmake(nlohmann_json) >= 3.7.3
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(libcurl) >= 7.58.0
%if %{with tests}
BuildRequires:  cmake(GTest)
%endif

%description
C++20 library for the Telegram Bot API supporting long polling, web hook
servers, and libcurl-based HTTPS requests.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
# TgBotConfig.cmake calls find_dependency() on Boost, CURL, and nlohmann_json
Requires:       boost-devel%{?_isa}
Requires:       json-devel%{?_isa}
Requires:       libcurl-devel%{?_isa}

%description devel
Header files, CMake package configuration, and development symbolic links for
%{name}.

%prep
%autosetup -p1

%conf
%cmake -G Ninja \
    -DBUILD_SHARED_LIBS:BOOL=ON \
    -DENABLE_TESTS:BOOL=%{?with_tests:ON}%{!?with_tests:OFF}

%build
%cmake_build

%install
%cmake_install

%check
%if %{with tests}
%ctest
%endif

%files
%license LICENSE
%doc README.md
%{_libdir}/libTgBot.so.2
%{_libdir}/libTgBot.so.%{version}

%files devel
%{_includedir}/tgbot/
%{_libdir}/libTgBot.so
%{_libdir}/cmake/TgBot/

%changelog
%autochangelog
