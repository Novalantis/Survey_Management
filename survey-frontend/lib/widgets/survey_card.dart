import 'package:flutter/material.dart';
import '../models/survey/survey_model.dart';
import '../routes/app_routes.dart';

class SurveyCard extends StatelessWidget {
  final Survey survey;

  const SurveyCard({super.key, required this.survey});

  Color _getStatusColor(String status) {
    switch (status.toLowerCase()) {
      case 'active':
      case 'approved':
        return Colors.teal;
      case 'draft':
        return Colors.orange;
      case 'archived':
        return Colors.red;
      case 'submitted':
        return Colors.blue;
      case 'rejected':
        return Colors.deepOrange;
      default:
        return Colors.grey;
    }
  }

  Widget _buildBadge(String label, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(4),
        border: Border.all(color: color),
      ),
      child: Text(
        label.toUpperCase(),
        style: TextStyle(
          color: color,
          fontSize: 10,
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    // Determine primary badge (Response status takes precedence if it exists)
    final String displayStatus = survey.latestResponseStatus ?? survey.status;
    final Color statusColor = _getStatusColor(displayStatus);

    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      elevation: 2,
      child: InkWell(
        onTap: survey.canOpen
            ? () => Navigator.pushNamed(
                  context,
                  AppRoutes.surveyPlayer,
                  arguments: survey.id,
                )
            : null,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Expanded(
                    child: Text(
                      survey.title,
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  if (survey.latestResponseStatus != null)
                    _buildBadge(survey.latestResponseStatus!, statusColor)
                  else
                    _buildBadge(survey.status, statusColor),
                ],
              ),
              const SizedBox(height: 8),
              if (survey.description != null)
                Text(
                  survey.description!,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(color: Colors.grey[600], fontSize: 14),
                ),
              const SizedBox(height: 16),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    children: [
                      Icon(Icons.history, size: 14, color: Colors.grey[600]),
                      const SizedBox(width: 4),
                      Text('v${survey.version}',
                          style: TextStyle(color: Colors.grey[600], fontSize: 12)),
                      const SizedBox(width: 16),
                      if (survey.questionCount != null) ...[
                        Icon(Icons.quiz, size: 14, color: Colors.grey[600]),
                        const SizedBox(width: 4),
                        Text('${survey.questionCount} Qs',
                            style: TextStyle(color: Colors.grey[600], fontSize: 12)),
                      ],
                    ],
                  ),
                  if (!survey.canOpen && survey.status.toLowerCase() != 'active')
                    Text(
                      'Locked',
                      style: TextStyle(color: Colors.red[300], fontSize: 12, fontStyle: FontStyle.italic),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
