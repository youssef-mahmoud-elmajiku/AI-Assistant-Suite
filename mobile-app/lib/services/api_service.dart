import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

class MedAIApiService {
  // Configurable Backend URL (Default emulator or local machine IP)
  static String baseUrl = "http://10.0.2.2:8000/api/v1"; // 10.0.2.2 for Android emulator, 127.0.0.1 for desktop/iOS
  static String? authToken;

  static void setBaseUrl(String url) {
    baseUrl = url;
  }

  static void setToken(String token) {
    authToken = token;
  }

  static Map<String, String> get _headers => {
    "Accept": "application/json",
    if (authToken != null) "Authorization": "Bearer $authToken",
  };

  /// Login as Doctor or Technician
  static Future<Map<String, dynamic>> login(String email, String password) async {
    final response = await http.post(
      Uri.parse("$baseUrl/auth/login"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({"email": email, "password": password}),
    );
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      authToken = data["access_token"];
      return data;
    } else {
      throw Exception("Login failed: ${response.body}");
    }
  }

  /// Get list of patients
  static Future<List<dynamic>> getPatients() async {
    final response = await http.get(Uri.parse("$baseUrl/patients/"), headers: _headers);
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    }
    throw Exception("Failed to load patients");
  }

  /// Upload Scan / Photograph with Modality
  static Future<Map<String, dynamic>> analyzeScan({
    required int patientId,
    required String modality,
    File? imageFile,
    Map<String, dynamic>? inputData,
  }) async {
    final uri = Uri.parse("$baseUrl/cases/analyze");
    final request = http.MultipartRequest("POST", uri);
    request.headers.addAll(_headers);

    request.fields["patient_id"] = patientId.toString();
    request.fields["modality"] = modality;
    if (inputData != null) {
      request.fields["input_data_json"] = jsonEncode(inputData);
    }

    if (imageFile != null) {
      final multipartFile = await http.MultipartFile.fromPath("file", imageFile.path);
      request.files.add(multipartFile);
    }

    final streamedResponse = await request.send();
    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode == 200) {
      return jsonDecode(utf8.decode(response.bodyBytes));
    } else {
      throw Exception("Analysis failed: ${response.body}");
    }
  }

  /// Get Patient Diagnostic Cases
  static Future<List<dynamic>> getCases({String? modality}) async {
    var url = "$baseUrl/cases/";
    if (modality != null) url += "?modality=$modality";
    final response = await http.get(Uri.parse(url), headers: _headers);
    if (response.statusCode == 200) {
      return jsonDecode(utf8.decode(response.bodyBytes));
    }
    throw Exception("Failed to load cases");
  }
}
