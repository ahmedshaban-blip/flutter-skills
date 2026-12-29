class UpdateGate {
  const UpdateGate(this.minimumVersion);

  final String minimumVersion;

  bool blocks(String current) => current.compareTo(minimumVersion) < 0;
}
