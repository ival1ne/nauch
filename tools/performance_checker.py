"""
Tool for checking API endpoint performance
"""
import time
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime
import statistics


class PerformanceChecker:
    """Class for checking API performance"""
    
    def check_performance(
        self,
        endpoint: str,
        method: str = "GET",
        iterations: int = 5,
        base_url: str = "",
        timeout: int = 30,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Check API endpoint performance
        
        Args:
            endpoint: Endpoint URL
            method: HTTP method (GET, POST, PUT, DELETE)
            iterations: Number of iterations for testing
            base_url: Base URL (if endpoint is relative)
            timeout: Timeout for each request
            **kwargs: Additional request parameters (headers, data, json, etc.)
            
        Returns:
            Performance check result
        """
        try:
            # Build full URL
            if base_url and not endpoint.startswith("http"):
                full_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            else:
                full_url = endpoint
            
            method_func = getattr(requests, method.lower(), requests.get)
            
            # Arrays for collecting metrics
            response_times = []
            status_codes = []
            response_sizes = []
            errors = []
            
            # Execute multiple requests
            for i in range(iterations):
                try:
                    start_time = time.time()
                    response = method_func(full_url, timeout=timeout, **kwargs)
                    response_time = time.time() - start_time
                    
                    response_times.append(response_time)
                    status_codes.append(response.status_code)
                    response_sizes.append(len(response.content))
                    
                except requests.exceptions.Timeout:
                    errors.append(f"Iteration {i+1}: Timeout")
                except requests.exceptions.RequestException as e:
                    errors.append(f"Iteration {i+1}: {str(e)}")
            
            # Calculate statistics
            if response_times:
                result = {
                    "timestamp": datetime.now().isoformat(),
                    "endpoint": full_url,
                    "method": method,
                    "iterations": iterations,
                    "successful_requests": len(response_times),
                    "failed_requests": len(errors),
                    "success_rate": len(response_times) / iterations * 100,
                    "performance": {
                        "response_time": {
                            "min": min(response_times),
                            "max": max(response_times),
                            "avg": statistics.mean(response_times),
                            "median": statistics.median(response_times),
                            "stdev": statistics.stdev(response_times) if len(response_times) > 1 else 0
                        },
                        "response_size": {
                            "min": min(response_sizes),
                            "max": max(response_sizes),
                            "avg": statistics.mean(response_sizes),
                            "total": sum(response_sizes)
                        }
                    },
                    "status_codes": {
                        "distribution": {code: status_codes.count(code) for code in set(status_codes)},
                        "most_common": max(set(status_codes), key=status_codes.count) if status_codes else None
                    },
                    "success": True
                }
                
                # Performance rating
                avg_time = result["performance"]["response_time"]["avg"]
                if avg_time < 0.5:
                    result["performance_rating"] = "excellent"
                elif avg_time < 1.0:
                    result["performance_rating"] = "good"
                elif avg_time < 2.0:
                    result["performance_rating"] = "acceptable"
                else:
                    result["performance_rating"] = "slow"
                
                # Recommendations
                recommendations = []
                if avg_time > 2.0:
                    recommendations.append("Response time exceeds 2 seconds - optimization recommended")
                if result["performance"]["response_time"]["stdev"] > avg_time * 0.5:
                    recommendations.append("High response time variability - possible performance issues")
                if len(errors) > 0:
                    recommendations.append(f"Found {len(errors)} errors during request execution")
                if result["success_rate"] < 100:
                    recommendations.append(f"Успешность запросов: {result['success_rate']:.1f}%")
                
                result["recommendations"] = recommendations
                
                if errors:
                    result["errors"] = errors
                
                return result
            else:
                return {
                    "timestamp": datetime.now().isoformat(),
                    "endpoint": full_url,
                    "method": method,
                    "iterations": iterations,
                    "success": False,
                    "error": "All requests failed",
                    "errors": errors
                }
                
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "endpoint": endpoint,
                "method": method,
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }
    
    def compare_performance(
        self,
        endpoints: List[Dict[str, str]],
        iterations: int = 5,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Сравнивает производительность нескольких эндпойнтов
        
        Args:
            endpoints: Список словарей с ключами 'endpoint', 'method', 'base_url'
            iterations: Количество итераций для каждого эндпойнта
            **kwargs: Дополнительные параметры
            
        Returns:
            Результат сравнения производительности
        """
        results = []
        for endpoint_config in endpoints:
            result = self.check_performance(
                endpoint=endpoint_config.get("endpoint", ""),
                method=endpoint_config.get("method", "GET"),
                iterations=iterations,
                base_url=endpoint_config.get("base_url", ""),
                **kwargs
            )
            results.append(result)
        
        # Находим самый быстрый и самый медленный
        successful_results = [r for r in results if r.get("success")]
        if successful_results:
            fastest = min(successful_results, key=lambda x: x["performance"]["response_time"]["avg"])
            slowest = max(successful_results, key=lambda x: x["performance"]["response_time"]["avg"])
            
            return {
                "timestamp": datetime.now().isoformat(),
                "comparison": {
                    "total_endpoints": len(endpoints),
                    "successful": len(successful_results),
                    "fastest": {
                        "endpoint": fastest["endpoint"],
                        "avg_time": fastest["performance"]["response_time"]["avg"]
                    },
                    "slowest": {
                        "endpoint": slowest["endpoint"],
                        "avg_time": slowest["performance"]["response_time"]["avg"]
                    }
                },
                "results": results,
                "success": True
            }
        
        return {
            "timestamp": datetime.now().isoformat(),
            "success": False,
            "error": "No successful requests",
            "results": results
        }


# Создаем экземпляр для использования
_performance_checker = PerformanceChecker()


def check_performance_tool(
    endpoint: str,
    method: str = "GET",
    iterations: int = 5,
    base_url: str = "",
    timeout: int = 30,
    **kwargs
) -> Dict[str, Any]:
    """
    Проверяет производительность API эндпойнта
    
    Args:
        endpoint: URL эндпойнта
        method: HTTP метод (GET, POST, PUT, DELETE)
        iterations: Количество итераций для усреднения (по умолчанию 5)
        base_url: Базовый URL (если endpoint относительный)
        timeout: Таймаут для каждого запроса в секундах
        **kwargs: Дополнительные параметры запроса
        
    Returns:
        Результат проверки производительности с метриками:
        - Время отклика (мин, макс, среднее, медиана)
        - Размер ответа
        - Статус коды
        - Рекомендации по оптимизации
        
    Example:
        check_performance_tool(
            endpoint="https://api.example.com/users",
            iterations=10
        )
    """
    return _performance_checker.check_performance(
        endpoint=endpoint,
        method=method,
        iterations=iterations,
        base_url=base_url,
        timeout=timeout,
        **kwargs
    )

