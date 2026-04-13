import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import 'dart:math' as math;
import '../providers/dashboard_provider.dart';

class DashboardProgressPanel extends StatelessWidget {
  const DashboardProgressPanel({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<DashboardProvider>(
      builder: (context, provider, child) {
        return Container(
          margin: const EdgeInsets.fromLTRB(16, 8, 16, 24),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(24),
            boxShadow: [
              BoxShadow(
                color: const Color(0xFF6750A4).withOpacity(0.08),
                blurRadius: 20,
                offset: const Offset(0, 10),
              ),
            ],
          ),
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.all(20),
                child: Row(
                  children: [
                    _buildCircularProgress(provider.completionRate),
                    const SizedBox(width: 24),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Overall Completion',
                            style: GoogleFonts.outfit(
                              fontSize: 16,
                              fontWeight: FontWeight.w600,
                              color: const Color(0xFF1D1B20),
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${provider.completedCount} of ${provider.totalActive} active surveys completed',
                            style: GoogleFonts.outfit(
                              fontSize: 13,
                              color: const Color(0xFF49454F),
                            ),
                          ),
                          if (provider.lastUpdated != null) ...[
                            const SizedBox(height: 8),
                            Text(
                              'Last updated: ${DateFormat('hh:mm a').format(provider.lastUpdated!)}',
                              style: GoogleFonts.outfit(
                                fontSize: 11,
                                fontStyle: FontStyle.italic,
                                color: Colors.grey.shade500,
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const Divider(height: 1),
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
                child: Row(
                  children: [
                    _buildStatCard(
                      'Pending Sync',
                      provider.pendingSyncCount.toString(),
                      Icons.sync,
                      const Color(0xFF0061A4),
                      hasBadge: provider.pendingSyncCount > 0,
                    ),
                    const SizedBox(width: 12),
                    _buildStatCard(
                      'Corrections',
                      provider.rejectedCount.toString(),
                      Icons.error_outline,
                      const Color(0xFFBA1A1A),
                      hasBadge: provider.rejectedCount > 0,
                    ),
                    const SizedBox(width: 12),
                    _buildStatCard(
                      'Local Drafts',
                      provider.draftsCount.toString(),
                      Icons.edit_note,
                      const Color(0xFF6750A4),
                    ),
                  ],
                ),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildCircularProgress(double percentage) {
    return Stack(
      alignment: Alignment.center,
      children: [
        SizedBox(
          height: 80,
          width: 80,
          child: CircularProgressIndicator(
            value: percentage / 100,
            strokeWidth: 8,
            backgroundColor: const Color(0xFFEADDFF),
            valueColor: const AlwaysStoppedAnimation<Color>(Color(0xFF6750A4)),
            strokeCap: StrokeCap.round,
          ),
        ),
        Text(
          '${percentage.toInt()}%',
          style: GoogleFonts.outfit(
            fontSize: 18,
            fontWeight: FontWeight.w700,
            color: const Color(0xFF6750A4),
          ),
        ),
      ],
    );
  }

  Widget _buildStatCard(
    String label,
    String value,
    IconData icon,
    Color color, {
    bool hasBadge = false,
  }) {
    return Container(
      width: 130,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: color.withOpacity(0.1)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Icon(icon, color: color, size: 20),
              if (hasBadge)
                Container(
                  width: 8,
                  height: 8,
                  decoration: BoxDecoration(
                    color: color,
                    shape: BoxShape.circle,
                  ),
                ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            value,
            style: GoogleFonts.outfit(
              fontSize: 20,
              fontWeight: FontWeight.w700,
              color: const Color(0xFF1D1B20),
            ),
          ),
          Text(
            label,
            style: GoogleFonts.outfit(
              fontSize: 12,
              fontWeight: FontWeight.w500,
              color: const Color(0xFF49454F),
            ),
          ),
        ],
      ),
    );
  }
}
