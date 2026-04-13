import 'package:flutter/material.dart';
import '../../../models/survey/question_model.dart';
import 'text_question_widget.dart';
import 'choice_question_widget.dart';
import 'likert_question_widget.dart';
import 'matrix_question_widget.dart';
import 'media_question_widget.dart';
import 'geo_question_widget.dart';
import 'signature_question_widget.dart';
import 'date_question_widget.dart';

class QuestionFactory extends StatelessWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const QuestionFactory({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    switch (question.type) {
      case 'text':
      case 'textarea':
        return TextQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'mcq':
        return ChoiceQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
          isMultiSelect: false,
        );
      case 'multi_select':
        return ChoiceQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
          isMultiSelect: true,
        );
      case 'likert':
        return LikertQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'matrix':
        return MatrixQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'media':
        return MediaQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'geo_auto':
        return GeoQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'signature':
        return SignatureQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      case 'date':
        return DateQuestionWidget(
          question: question,
          initialValue: initialValue,
          onChanged: onChanged,
        );
      default:
        return Center(
          child: Text('Unsupported question type: ${question.type}'),
        );
    }
  }
}
