import pytest
from unittest.mock import Mock, patch

# Предположим, что у вас есть сервис регистрации
class UserService:
    def __init__(self, user_repository, email_service):
        self.user_repository = user_repository
        self.email_service = email_service

    def register(self, email, password, name):
        # Проверка существования пользователя
        if self.user_repository.find_by_email(email):
            raise ValueError("Пользователь с таким email уже существует")
        
        # Создание пользователя (упрощенно)
        user = {"email": email, "name": name, "password": password}
        self.user_repository.save(user)
        self.email_service.send_welcome_email(email)
        return user

# Тесты
class TestUserService:

    @pytest.fixture
    def mocks(self):
        # Создаем заглушки (моки) для зависимостей
        mock_repo = Mock()
        mock_email = Mock()
        return mock_repo, mock_email, UserService(mock_repo, mock_email)

    def test_register_success(self, mocks):
        """Проверка успешной регистрации нового пользователя"""
        mock_repo, mock_email, service = mocks
        
        # Настраиваем поведение мока: пользователя нет в базе
        mock_repo.find_by_email.return_value = None
        
        # Вызываем метод регистрации
        result = service.register("test@example.com", "strong_password", "Ivan")
        
        # Проверяем результат
        assert result["email"] == "test@example.com"
        assert result["name"] == "Ivan"
        
        # Проверяем, что методы зависимостей были вызваны
        mock_repo.save.assert_called_once()
        mock_email.send_welcome_email.assert_called_once_with("test@example.com")

    def test_register_existing_user(self, mocks):
        """Проверка обработки ошибки при регистрации существующего пользователя"""
        mock_repo, mock_email, service = mocks
        
        # Настраиваем поведение мока: пользователь уже есть
        mock_repo.find_by_email.return_value = {"email": "test@example.com"}
        
        # Ожидаем возникновение исключения
        with pytest.raises(ValueError, match="Пользователь с таким email уже существует"):
            service.register("test@example.com", "password123", "Ivan")
        
        # Проверяем, что сохранение и отправка письма НЕ произошли
        mock_repo.save.assert_not_called()
        mock_email.send_welcome_email.assert_not_called()