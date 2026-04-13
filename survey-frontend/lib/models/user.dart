class User {
  final String id;
  final String name;
  final String email;
  final String phone;
  final int? age;
  final String role;
  final String status;

  User({
    required this.id,
    required this.name,
    required this.email,
    required this.phone,
    this.age,
    required this.role,
    required this.status,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      name: json['name'],
      email: json['email'],
      phone: json['phone'],
      age: json['age'],
      role: json['role']?['role_name'] ?? 'respondent',
      status: json['status'],
    );
  }
}
