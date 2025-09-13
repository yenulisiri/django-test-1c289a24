import json
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        ViewTests.result_memory = 0.0  # Initialize the class variable

    def test_get_endpoint(self):
        """Test GET requests to API endpoints."""
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], ViewTests.result_memory)

    def test_post_addition_success(self):
        """TC001: Persist correct sum of two positive floats."""
        data = {'operation': 'add', 'num1': 3.14, 'num2': 2.71}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.85)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 3.14)
        self.assertEqual(calculation.num2, 2.71)
        self.assertEqual(calculation.result, 5.85)
        self.assertEqual(calculation.operation, '+')

    def test_post_addition_negative_float_success(self):
        """TC002: Persist correct sum of positive and negative floats."""
        data = {'operation': 'add', 'num1': 5.0, 'num2': -2.5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.5)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 5.0)
        self.assertEqual(calculation.num2, -2.5)
        self.assertEqual(calculation.result, 2.5)
        self.assertEqual(calculation.operation, '+')

    def test_post_addition_invalid_input(self):
        """TC003: Reject request with non-numeric input."""
        data = {'operation': 'add', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_addition_missing_fields(self):
            data = {'num1': 'abc', 'num2': 2.0}
            response = self.client.post(self.calculate_url, data, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn('Missing required fields', response.data['error'])
            self.assertEqual(Calculation.objects.count(), 0)

    def test_post_subtraction_success(self):
        """Requirement 2 TC001: Calculate and Persist Valid Difference"""
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.25}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.25)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.25)
        self.assertEqual(calculation.result, 5.25)
        self.assertEqual(calculation.operation, '-')

    def test_post_subtraction_negative_result_success(self):
        """Requirement 2 TC002: Handle Negative Result and Persist"""
        data = {'operation': 'subtract', 'num1': 5.0, 'num2': 12.5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -7.5)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 5.0)
        self.assertEqual(calculation.num2, 12.5)
        self.assertEqual(calculation.result, -7.5)
        self.assertEqual(calculation.operation, '-')

    def test_post_subtraction_invalid_input(self):
        """Requirement 2 TC003: Reject Invalid Input: Non-Numeric Operand"""
        data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_multiplication_success(self):
        """Requirement 3 TC001: Multiply two positive floats and persist result"""
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 2.5)
        self.assertEqual(calculation.num2, 4.0)
        self.assertEqual(calculation.result, 10.0)
        self.assertEqual(calculation.operation, '*')

    def test_post_multiplication_negative_positive_success(self):
        """Requirement 3 TC002: Multiply negative and positive float and persist result"""
        data = {'operation': 'multiply', 'num1': -3.0, 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -15.0)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, -3.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.result, -15.0)
        self.assertEqual(calculation.operation, '*')

    def test_post_multiplication_invalid_input(self):
        """Requirement 3 TC003: Reject multiplication with invalid float1"""
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_division_success(self):
        """Requirement 4 TC001: Calculate and Persist Valid Quotient"""
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 2.0)
        self.assertEqual(calculation.result, 5.0)
        self.assertEqual(calculation.operation, '/')

    def test_post_division_negative_success(self):
        """Requirement 4 TC002: Calculate and Persist Quotient with Negative Numbers"""
        data = {'operation': 'divide', 'num1': -10.0, 'num2': -2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, -10.0)
        self.assertEqual(calculation.num2, -2.0)
        self.assertEqual(calculation.result, 5.0)
        self.assertEqual(calculation.operation, '/')

    def test_post_division_by_zero(self):
        """Requirement 4 TC003: Reject Division by Zero"""
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Cannot divide by zero', response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_division_invalid_input(self):
        """Requirement 4 TC004: Reject Invalid Data Types"""
        data = {'operation': 'divide', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_store_and_retrieve_result(self):
        """Requirement 5 TC001: Store and Retrieve Valid Calculation Result"""
        data = {'operation': 'add', 'num1': 10, 'num2': 5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, 15.0)

    def test_update_stored_result(self):
        """Requirement 5 TC002: Update Stored Result with New Calculation"""
        data1 = {'operation': 'add', 'num1': 20, 'num2': 5}
        response1 = self.client.post(self.calculate_url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data['result'], 25.0)
        self.assertEqual(ViewTests.result_memory, 25.0)

        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, 25.0)

        data2 = {'operation': 'subtract', 'num1': 10, 'num2': 5}
        response2 = self.client.post(self.calculate_url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 5.0)
        self.assertEqual(ViewTests.result_memory, 5.0)

        self.assertEqual(Calculation.objects.count(), 2)
        calculation = Calculation.objects.last()
        self.assertEqual(calculation.result, 5.0)


    def test_clear_operation(self):
        """Requirement 6 TC001: Successfully reset calculator state"""
        data = {'operation': 'add', 'num1': 10, 'num2': 5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)
        self.assertEqual(ViewTests.result_memory, 15.0)

        data_clear = {'operation': 'clear'}
        response_clear = self.client.post(self.calculate_url, data_clear, format='json')
        self.assertEqual(response_clear.status_code, status.HTTP_200_OK)
        self.assertEqual(response_clear.data['result'], 0.0)
        self.assertEqual(ViewTests.result_memory, 0.0)

        response_get = self.client.get(self.calculate_url)
        self.assertEqual(response_get.status_code, status.HTTP_200_OK)
        self.assertEqual(response_get.data['result'], 0.0)

        self.assertEqual(Calculation.objects.count(), 2) #Should be one previous calc, and one clear operation persisted to the database.
        clear_operation = Calculation.objects.last()

        self.assertEqual(clear_operation.result, 0.0)
        self.assertEqual(clear_operation.operation, 'clear')

    def test_clear_operation_idempotent(self):
            """Requirement 6 TC002: Clear operation idempotent"""
            data_clear = {'operation': 'clear'}
            response_clear = self.client.post(self.calculate_url, data_clear, format='json')
            self.assertEqual(response_clear.status_code, status.HTTP_200_OK)
            self.assertEqual(response_clear.data['result'], 0.0)
            self.assertEqual(ViewTests.result_memory, 0.0)

            self.assertEqual(Calculation.objects.count(), 1)
            clear_operation = Calculation.objects.last()

            self.assertEqual(clear_operation.result, 0.0)
            self.assertEqual(clear_operation.operation, 'clear')

            data_clear2 = {'operation': 'clear'}
            response_clear2 = self.client.post(self.calculate_url, data_clear2, format='json')
            self.assertEqual(response_clear2.status_code, status.HTTP_200_OK)
            self.assertEqual(response_clear2.data['result'], 0.0)
            self.assertEqual(ViewTests.result_memory, 0.0)

            self.assertEqual(Calculation.objects.count(), 2)
            clear_operation2 = Calculation.objects.last()

            self.assertEqual(clear_operation2.result, 0.0)
            self.assertEqual(clear_operation2.operation, 'clear')