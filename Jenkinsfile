pipeline {
    agent any

    environment {
        CI = 'true'
        TEST_BASE_URL = 'http://10.150.48.60/innoe-web'
        JAVA_HOME = 'C:\\jdk-25.0.1'
    }

    options {
        timeout(time: 10, unit: 'MINUTES')
        timestamps()
    }

    stages {
        stage('安装依赖') {
            steps {
                bat '''
                    python -m pip install --upgrade pip
                    pip install pytest playwright allure-pytest
                    playwright install chromium
                '''
            }
        }

        stage('运行E2E测试') {
            steps {
                dir('innoe-tests') {
                    bat 'python -m pytest tests/ -v --tb=short --alluredir=allure-results --clean-alluredir'
                }
            }
        }
    }

    post {
        always {
            allure includeProperties: false,
                   jdk: '',
                   results: [[path: 'innoe-tests/allure-results']]
            archiveArtifacts artifacts: 'innoe-tests/screenshots/**', allowEmptyArchive: true
        }
        failure {
            echo '测试失败，请检查 Allure 报告和截图'
        }
        success {
            echo '所有测试通过'
        }
    }
}
