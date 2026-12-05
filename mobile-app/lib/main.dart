import 'package:flutter/material.dart';
import '../constants/theme.dart';
import '../services/api_service.dart';

void main() {
  runApp(const MedAIMobileApp());
}

class MedAIMobileApp extends StatelessWidget {
  const MedAIMobileApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'MedAI Mobile',
      debugShowCheckedModeBanner: false,
      theme: MedAITheme.darkTheme,
      home: const HomeDashboardScreen(),
    );
  }
}

class HomeDashboardScreen extends StatefulWidget {
  const HomeDashboardScreen({Key? key}) : super(key: key);

  @override
  State<HomeDashboardScreen> createState() => _HomeDashboardScreenState();
}

class _HomeDashboardScreenState extends State<HomeDashboardScreen> {
  int _currentIndex = 0;
  List<dynamic> _cases = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _fetchRecentCases();
  }

  Future<void> _fetchRecentCases() async {
    try {
      final cases = await MedAIApiService.getCases();
      setState(() {
        _cases = cases;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.health_and_safety, color: MedAITheme.primary),
            SizedBox(width: 8),
            Text('منصة MedAI الذكية'),
          ],
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _fetchRecentCases,
          )
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Medical Disclaimer Alert
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.amber.shade900.withOpacity(0.25),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.amber.shade700),
              ),
              child: const Row(
                children: [
                  Icon(Icons.info_outline, color: Colors.amber),
                  SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      'تنبيه: أداة دعم قرار إكلينيكي بالذكاء الاصطناعي - القرار النهائي للطبيب المعالج.',
                      style: TextStyle(fontSize: 12, color: Colors.amberAccent),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 18),

            // Diagnostic Modalities Quick Launch Grid
            const Text(
              'الفحوصات السريعة (AI Modules)',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),
            GridView.count(
              crossAxisCount: 2,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
              childAspectRatio: 1.3,
              children: [
                _buildModalityCard('رنين المخ', 'Brain MRI + CAM', Icons.psychology, Colors.purple, 'brain_mri'),
                _buildModalityCard('القلب ورسم القلب', 'Heart ECG & Risk', Icons.favorite, Colors.red, 'heart_ecg'),
                _buildModalityCard('تحاليل الكبد والصفراء', 'Liver Lab & Jaundice', Icons.science, Colors.teal, 'liver_lab'),
                _buildModalityCard('تصنيف الحروق', 'Skin Burn Severity', Icons.local_fire_department, Colors.orange, 'skin_burns'),
              ],
            ),
            const SizedBox(height: 22),

            // Recent Cases Section
            const Text(
              'آخر الحالات المشخصة',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            if (_isLoading)
              const Center(child: CircularProgressIndicator())
            else if (_cases.isEmpty)
              const Center(
                child: Padding(
                  padding: EdgeInsets.all(24.0),
                  child: Text('لا توجد حالات حالياً. اختر فحصاً للبدء.', style: TextStyle(color: Colors.grey)),
                ),
              )
            else
              ListView.builder(
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                itemCount: _cases.take(5).length,
                itemBuilder: (context, index) {
                  final item = _cases[index];
                  return Card(
                    margin: const EdgeInsets.only(bottom: 10),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    child: ListTile(
                      leading: CircleAvatar(
                        backgroundColor: MedAITheme.primary.withOpacity(0.2),
                        child: const Icon(Icons.medical_services, color: MedAITheme.primary),
                      ),
                      title: Text(item['case_number'] ?? 'Case'),
                      subtitle: Text('${item['ai_prediction'] ?? "تم التحليل"} - ثقة: ${(item['confidence_score'] ?? 0) * 100}%'),
                      trailing: const Icon(Icons.arrow_forward_ios, size: 14),
                    ),
                  );
                },
              ),
          ],
        ),
      ),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (idx) => setState(() => _currentIndex = idx),
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.dashboard), label: 'الرئيسية'),
          BottomNavigationBarItem(icon: Icon(Icons.camera_alt), label: 'مسح سريع'),
          BottomNavigationBarItem(icon: Icon(Icons.history), label: 'السجلات'),
        ],
      ),
    );
  }

  Widget _buildModalityCard(String title, String subtitle, IconData icon, Color color, String modalityKey) {
    return InkWell(
      onTap: () {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('بدء فحص: $title عبر الكاميرا أو رفع ملف')),
        );
      },
      borderRadius: BorderRadius.circular(14),
      child: Container(
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: MedAITheme.cardDark,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: color.withOpacity(0.4)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            CircleAvatar(
              radius: 18,
              backgroundColor: color.withOpacity(0.2),
              child: Icon(icon, color: color, size: 20),
            ),
            const SizedBox(height: 8),
            Text(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
            Text(subtitle, style: TextStyle(fontSize: 10, color: Colors.grey.shade400)),
          ],
        ),
      ),
    );
  }
}
