import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:provider/provider.dart';
import '../../../models/survey/question_model.dart';
import '../../../providers/survey_execution_provider.dart';
import 'package:google_fonts/google_fonts.dart';

class GeoQuestionWidget extends StatefulWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const GeoQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  State<GeoQuestionWidget> createState() => _GeoQuestionWidgetState();
}

class _GeoQuestionWidgetState extends State<GeoQuestionWidget> {
  bool _isCapturing = false;
  String? _displayText;

  @override
  void initState() {
    super.initState();
    final provider = context.read<SurveyExecutionProvider>();
    if (provider.draft?.latitude != null) {
      _displayText = "Captured: ${provider.draft!.latitude!.toStringAsFixed(4)}, ${provider.draft!.longitude!.toStringAsFixed(4)}";
    }
  }

  Future<void> _captureLocation() async {
    setState(() {
      _isCapturing = true;
      _displayText = "Capturing location...";
    });

    try {
      LocationPermission permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }

      if (permission == LocationPermission.whileInUse || permission == LocationPermission.always) {
        final position = await Geolocator.getCurrentPosition(
          desiredAccuracy: LocationAccuracy.high,
        );
        
        if (mounted) {
          context.read<SurveyExecutionProvider>().updateGeoLocation(
            position.latitude,
            position.longitude,
            DateTime.now(),
          );
          
          setState(() {
            _displayText = "Captured: ${position.latitude.toStringAsFixed(4)}, ${position.longitude.toStringAsFixed(4)}";
            _isCapturing = false;
          });
          
          // Also mark this question as answered (though values go to root metadata)
          widget.onChanged("captured");
        }
      } else {
        setState(() {
          _displayText = "Location permission denied";
          _isCapturing = false;
        });
      }
    } catch (e) {
      setState(() {
        _displayText = "Error: $e";
        _isCapturing = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  widget.question.text,
                  style: GoogleFonts.outfit(
                    fontSize: 18,
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF1A1C1E),
                  ),
                ),
              ),
              if (widget.question.required)
                const Text(
                  ' *',
                  style: TextStyle(color: Colors.red, fontSize: 18),
                ),
            ],
          ),
          const SizedBox(height: 24),
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              color: const Color(0xFFF1F4F9),
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: const Color(0xFFE1E2E9)),
            ),
            child: Column(
              children: [
                const Icon(Icons.location_on_outlined, size: 48, color: Color(0xFF6750A4)),
                const SizedBox(height: 16),
                Text(
                  _displayText ?? "Location not captured",
                  textAlign: TextAlign.center,
                  style: GoogleFonts.outfit(
                    fontSize: 16,
                    color: _displayText?.startsWith("Error") == true ? Colors.red : Colors.black87,
                  ),
                ),
                const SizedBox(height: 24),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: _isCapturing ? null : _captureLocation,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFF6750A4),
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                    child: _isCapturing
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                          )
                        : Text(
                            "Capture Current Location",
                            style: GoogleFonts.outfit(fontWeight: FontWeight.w600),
                          ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
