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
                    sh 'npx eslint . --ext .js --format json -o ../eslint-report.json || true'
                }
                echo 'Linting completed. Results saved to eslint-report.json'
            }
        }

        stage('Code Build') {
            steps {
                echo '========== Stage 2: Code Build =========='
                dir('app') {
                    sh 'npm install --production'
                    sh 'npm ls --depth=0'
                }
                echo 'Build completed successfully.'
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
                    docker run --rm \
                        --network todo-app-ci_app-network \
                        -e APP_URL=http://todo-app:3000 \
                        -v $(pwd)/selenium-reports:/reports \
                        selenium-tests \
                        python test_app.py
                '''
                echo 'Selenium tests completed. Reports saved.'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: "${REPORT_DIR}/*.xml"
                    archiveArtifacts artifacts: "${REPORT_DIR}/*.xml", allowEmptyArchive: true
                }
            }
        }

        stage('Email Notification') {
            steps {
                echo '========== Stage 5: Email Notification =========='
                echo 'Sending email notification...'
            }
            post {
                always {
                    emailext(
                        subject: "Jenkins Build #${BUILD_NUMBER} - ${currentBuild.currentResult}",
                        body: """
                            <h2>Jenkins Pipeline Execution Report</h2>
                            <p><b>Build Number:</b> ${BUILD_NUMBER}</p>
                            <p><b>Status:</b> ${currentBuild.currentResult}</p>
                            <p><b>Build URL:</b> <a href="${BUILD_URL}">${BUILD_URL}</a></p>
                            <p><b>Project:</b> ${JOB_NAME}</p>
                            <p><b>Duration:</b> ${currentBuild.durationString}</p>
                        """,
                        to: 'sadataliofficial1962@gmail.com',
                        attachmentsPattern: "${REPORT_DIR}/report.xml",
                        mimeType: 'text/html'
                    )
                }
            }
        }
    }

    post {
        always {
            echo 'Pipeline execution completed.'
        }
        success {
            echo 'Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed!'
            sh 'docker-compose down --remove-orphans || true'
        }
    }
}
