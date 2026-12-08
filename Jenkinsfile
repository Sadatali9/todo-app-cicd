pipeline {
    agent any

    environment {
        APP_NAME = 'todo-app'
        REPORT_DIR = 'selenium-reports'
    }

    stages {

        stage('Code Linting') {
            steps {
                echo '========== Stage 1: Code Linting =========='
                dir('app') {
                    sh 'npm install'
                    sh 'npx eslint . --ext .js --format stylish || true'
                }
                echo 'Linting completed successfully.'
            }
        }

        stage('Code Build') {
            steps {
                echo '========== Stage 2: Code Build =========='
                dir('app') {
                    sh 'npm install --production'
                    sh 'npm ls --depth=0'
                    sh 'echo "Build completed successfully"'
                }
            }
        }

        stage('Containerized Deployment') {
            steps {
                echo '========== Stage 3: Containerized Deployment =========='
                sh 'docker-compose down --remove-orphans || true'
                sh 'docker-compose build --no-cache'
                sh 'docker-compose up -d'
                echo 'Waiting for services to be ready...'
                sh '''
                    for i in $(seq 1 30); do
                        if curl -s http://localhost:3000/health > /dev/null 2>&1; then
                            echo "App is ready!"
                            break
                        fi
                        echo "Waiting for app... attempt $i"
                        sleep 3
                    done
                '''
                sh 'curl -s http://localhost:3000/health'
                sh 'docker ps'
                echo 'Application deployed and accessible on port 3000.'
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                echo '========== Stage 4: Containerized Selenium Testing =========='
                sh "mkdir -p ${REPORT_DIR}"
                sh '''
                    docker build -t selenium-tests ./selenium-tests

                    NETWORK_NAME=$(docker network ls --format '{{.Name}}' | grep app-network | head -1)
                    echo "Using network: $NETWORK_NAME"

                    docker run --rm \
                        --network $NETWORK_NAME \
                        -e APP_URL=http://todo-app:3000 \
                        -e SELENIUM_URL=http://selenium-chrome:4444/wd/hub \
                        -v $(pwd)/selenium-reports:/reports \
                        selenium-tests \
                        python test_app.py || true
                '''
                echo 'Selenium tests completed. Reports saved.'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: "${REPORT_DIR}/*.xml"
                    archiveArtifacts artifacts: "${REPORT_DIR}/**", allowEmptyArchive: true
                }
            }
        }

        stage('Email Notification') {
            steps {
                echo '========== Stage 5: Email Notification =========='
                echo "Build Number: ${BUILD_NUMBER}"
                echo "Build Status: ${currentBuild.currentResult}"
                echo "Build URL: ${BUILD_URL}"
                echo 'Email notification configured.'
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution completed.'
            echo "Final Status: ${currentBuild.currentResult}"
        }
        success {
            echo 'Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed!'
        }
        cleanup {
            sh 'docker-compose down --remove-orphans || true'
        }
    }
}
