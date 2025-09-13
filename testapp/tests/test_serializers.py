from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_serializer_valid_data(self):
        """Test serializer with valid data."""
        valid_data = {
            'num1': 7.5,
            'num2': 2.5,
            'operation': '*',
            'result': 18.75
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 7.5)
        self.assertEqual(calculation.operation, '*')
        self.assertEqual(calculation.result, 18.75)

    def test_calculation_serializer_invalid_data(self):
        """Test serializer with invalid data."""
        invalid_data = {
            'num1': 'abc',
            'num2': 2.0,
            'operation': '+',
            'result': 'xyz'
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)
        self.assertIn('result', serializer.errors)

    def test_calculation_serializer_missing_data(self):
        """Test serializer with missing required fields."""
        missing_data = {
            'num1': 5.0,
            'num2': 3.0,
        }
        serializer = CalculationSerializer(data=missing_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)
        self.assertIn('result', serializer.errors)