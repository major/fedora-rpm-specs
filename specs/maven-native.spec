Name:          maven-native
Version:       1.2.2
Release:       1%{?dist}
Summary:       Compile C and C++ source under Maven
License:       Apache-2.0 AND LicenseRef-Callaway-MIT
URL:           https://github.com/mojohaus/maven-native/
Source0:       https://repo1.maven.org/maven2/org/codehaus/mojo/natives/%{name}/%{version}/%{name}-%{version}.zip

BuildRequires: maven-local-openjdk25
BuildRequires: mojo-parent
BuildRequires: mvn(javax.inject:javax.inject)
BuildRequires: mvn(org.apache.bcel:bcel)
BuildRequires: mvn(org.apache.maven:maven-artifact)
BuildRequires: mvn(org.apache.maven:maven-core)
BuildRequires: mvn(org.apache.maven:maven-model)
BuildRequires: mvn(org.apache.maven:maven-plugin-api)
BuildRequires: mvn(org.apache.maven.plugin-tools:maven-plugin-annotations)
BuildRequires: mvn(org.apache.maven.plugins:maven-plugin-plugin)
BuildRequires: mvn(org.codehaus.plexus:plexus-archiver)
BuildRequires: mvn(org.codehaus.plexus:plexus-utils)
BuildRequires: mvn(org.eclipse.sisu:sisu-maven-plugin)
BuildRequires: mvn(org.slf4j:slf4j-api)

BuildArch:     noarch
ExclusiveArch:  %{java_arches} noarch

%description
Maven Native compiles C and C++ sources under Maven with native compilers.

%package components
Summary:       Maven Native Components

%description components
Native compiler and linker components for Maven Native.

%package -n native-maven-plugin
Summary:       Native Maven Plugin

%description -n native-maven-plugin
Maven plugin for building native sources.

%package javadoc
Summary:       Javadoc for %{name}

%description javadoc
API documentation for %{name}.

%prep
%setup -q -n %{name}-%{version}

# Do not build the test-only reactor module.
%pom_disable_module maven-native-test

# The upstream sortpom plugin is not needed for Fedora builds.
%pom_remove_plugin com.github.ekryd.sortpom:sortpom-maven-plugin

# Do not activate the integration-test profile (run-its).
# Keep the Sisu index generation needed by the production modules.

%mvn_package ":%{name}" %{name}
%mvn_package ":%{name}-api" %{name}
%mvn_package ":%{name}-components" components
%mvn_package ":%{name}-bcc" components
%mvn_package ":%{name}-generic-c" components
%mvn_package ":%{name}-gnucobol" components
%mvn_package ":%{name}-javah" components
%mvn_package ":%{name}-manager" components
%mvn_package ":%{name}-msvc" components
%mvn_package ":%{name}-mingw" components
%mvn_package ":native-maven-plugin" native-maven-plugin

%build
# -f skips test execution; -s skips test compilation in XMvn.
%mvn_build -f -s --xmvn-javadoc

%install
%mvn_install

%files -f .mfiles-%{name}
%license LICENSE.txt

%files components -f .mfiles-components
%license LICENSE.txt

%files -n native-maven-plugin -f .mfiles-native-maven-plugin
%license LICENSE.txt

%files javadoc -f .mfiles-javadoc
%license LICENSE.txt

%changelog
* Wed Dec 09 2026 Nicolas De Amicis <deamicis@bluewin.ch> - 1.2.2-1
- Update to 1.2.2
- Use upstream Sisu component indexing
- Disable tests during the Fedora build

* Thu Jul 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.25.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.24.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Tue Jul 29 2025 jiri vanek <jvanek@redhat.com> - 1.0-0.23.alpha.11
- Rebuilt for java-25-openjdk as preffered jdk

* Thu Jul 24 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.22.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Fri Jan 17 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.21.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Mon Sep 02 2024 Miroslav SuchÃ½ <msuchy@redhat.com> - 1.0-0.20.alpha.11
- convert license to SPDX

* Thu Jul 18 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.19.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Tue Feb 27 2024 Jiri Vanek <jvanek@redhat.com> - 1.0-0.18.alpha.11
- Rebuilt for java-21-openjdk as system jdk

* Thu Jan 25 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.17.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sun Jan 21 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.16.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jul 27 2023 Nicolas De Amicis <deamicis@bluewin.ch> - 1.0-0.15.alpha.11
- Remove dependency plexus-component-api

* Thu Jul 20 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.14.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.13.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.12.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Fri Jul 08 2022 Jiri Vanek <jvanek@redhat.com> - 1.0-0.11.alpha.11
- Rebuilt for Drop i686 JDKs

* Sat Feb 05 2022 Jiri Vanek <jvanek@redhat.com> - 1.0-0.10.alpha.11
- Rebuilt for java-17-openjdk as system jdk

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.9.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.8.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Jan 26 2021 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.7.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Tue Jul 28 2020 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.6.alpha.11
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Fri Jul 24 2020 Nicolas De Amicis <deamicis@bluewin.ch> - 1.0-0.5.alpha.11
- Removing not used dependency commons-lang

* Fri Jul 10 2020 Jiri Vanek <jvanek@redhat.com> - 1.0-0.4.alpha.11
- Rebuilt for JDK-11, see https://fedoraproject.org/wiki/Changes/Java11

* Wed Jun 10 2020 Nicolas De Amicis <deamicis@bluewin.ch> - 1.0-0.3.alpha.11
- Use XMvn javadoc

* Wed Apr 08 2020 Nicolas De Amicis <deamicis@bluewin.ch> - 1.0-0.2.alpha.11
- add missing files (plexus components.xml) see bug 1822109

* Thu Feb 20 2020 Nicolas De Amicis <deamicis@bluewin.ch> 1.0-0.1.alpha.11
- update to 1.0-alpha-11

* Thu Jul 25 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.17.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Fri Feb 01 2019 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.16.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Fri Jul 13 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.15.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Thu Feb 08 2018 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.14.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Wed Jul 26 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.13.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_27_Mass_Rebuild

* Fri Feb 10 2017 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.12.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_26_Mass_Rebuild

* Thu Feb 04 2016 Fedora Release Engineering <releng@fedoraproject.org> - 1.0-0.11.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_24_Mass_Rebuild

* Wed Jun 17 2015 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.0-0.10.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_23_Mass_Rebuild

* Tue Feb 10 2015 gil cattaneo <puntogil@libero.it> 1.0-0.9.alpha.8
- introduce license macro

* Thu Jan 15 2015 Mikolaj Izdebski <mizdebsk@redhat.com> - 1.0-0.8.alpha.8
- Rebuild to fix Maven auto-requires

* Sun Jun 22 2014 Peter Robinson <pbrobinson@fedoraproject.org> 1.0-0.7.alpha.8
- Bump Release. "0.6.alpha.7" is larger than "0.1.alpha.8" in rpm parlance

* Sat Jun 07 2014 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.0-0.2.alpha.8
- Rebuilt for https://fedoraproject.org/wiki/Fedora_21_Mass_Rebuild

* Tue May 20 2014 gil cattaneo <puntogil@libero.it> 1.0-0.1.alpha.8
- update to 1.0-alpha-8

* Fri Mar 28 2014 Michael Simacek <msimacek@redhat.com> - 1.0-0.6.alpha.7
- Use Requires: java-headless rebuild (#1067528)

* Sat Aug 03 2013 Fedora Release Engineering <rel-eng@lists.fedoraproject.org> - 1.0-0.5.alpha.7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_20_Mass_Rebuild

* Mon Jul 08 2013 gil cattaneo <puntogil@libero.it> 1.0-0.4.alpha.7
- switch to XMvn
- minor changes to adapt to current guideline

* Tue Jun 11 2013 gil cattaneo <puntogil@libero.it> 1.0-0.3.alpha.7
- fix license tag

* Tue Oct 30 2012 gil cattaneo <puntogil@libero.it> 1.0-0.2.alpha.7
- fix javac target

* Mon Oct 08 2012 gil cattaneo <puntogil@libero.it> 1.0-0.1.alpha.7
- initial rpm