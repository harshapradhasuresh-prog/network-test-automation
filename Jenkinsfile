pipeline {
    agent any
    options { disableConcurrentBuilds() }
    stages {
        stage('Setup') {
            steps {
                sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt'
            }
        }
        stage('Deploy lab') {
            steps {
                sh 'containerlab deploy -t lab.clab.yml --reconfigure'
            }
        }
        stage('Test') {
            steps {
                sh '.venv/bin/robot -d results tests/network.robot'
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'results/**', allowEmptyArchive: true
            sh 'containerlab destroy -t lab.clab.yml --cleanup'
        }
    }
}
