/*
   Licensed to the Apache Software Foundation (ASF) under one or more
   contributor license agreements.  See the NOTICE file distributed with
   this work for additional information regarding copyright ownership.
   The ASF licenses this file to You under the Apache License, Version 2.0
   (the "License"); you may not use this file except in compliance with
   the License.  You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
*/
var showControllersOnly = false;
var seriesFilter = "";
var filtersOnlySampleSeries = true;

/*
 * Add header in statistics table to group metrics by category
 * format
 *
 */
function summaryTableHeader(header) {
    var newRow = header.insertRow(-1);
    newRow.className = "tablesorter-no-sort";
    var cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Requests";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 3;
    cell.innerHTML = "Executions";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 7;
    cell.innerHTML = "Response Times (ms)";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Throughput";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 2;
    cell.innerHTML = "Network (KB/sec)";
    newRow.appendChild(cell);
}

/*
 * Populates the table identified by id parameter with the specified data and
 * format
 *
 */
function createTable(table, info, formatter, defaultSorts, seriesIndex, headerCreator) {
    var tableRef = table[0];

    // Create header and populate it with data.titles array
    var header = tableRef.createTHead();

    // Call callback is available
    if(headerCreator) {
        headerCreator(header);
    }

    var newRow = header.insertRow(-1);
    for (var index = 0; index < info.titles.length; index++) {
        var cell = document.createElement('th');
        cell.innerHTML = info.titles[index];
        newRow.appendChild(cell);
    }

    var tBody;

    // Create overall body if defined
    if(info.overall){
        tBody = document.createElement('tbody');
        tBody.className = "tablesorter-no-sort";
        tableRef.appendChild(tBody);
        var newRow = tBody.insertRow(-1);
        var data = info.overall.data;
        for(var index=0;index < data.length; index++){
            var cell = newRow.insertCell(-1);
            cell.innerHTML = formatter ? formatter(index, data[index]): data[index];
        }
    }

    // Create regular body
    tBody = document.createElement('tbody');
    tableRef.appendChild(tBody);

    var regexp;
    if(seriesFilter) {
        regexp = new RegExp(seriesFilter, 'i');
    }
    // Populate body with data.items array
    for(var index=0; index < info.items.length; index++){
        var item = info.items[index];
        if((!regexp || filtersOnlySampleSeries && !info.supportsControllersDiscrimination || regexp.test(item.data[seriesIndex]))
                &&
                (!showControllersOnly || !info.supportsControllersDiscrimination || item.isController)){
            if(item.data.length > 0) {
                var newRow = tBody.insertRow(-1);
                for(var col=0; col < item.data.length; col++){
                    var cell = newRow.insertCell(-1);
                    cell.innerHTML = formatter ? formatter(col, item.data[col]) : item.data[col];
                }
            }
        }
    }

    // Add support of columns sort
    table.tablesorter({sortList : defaultSorts});
}

$(document).ready(function() {

    // Customize table sorter default options
    $.extend( $.tablesorter.defaults, {
        theme: 'blue',
        cssInfoBlock: "tablesorter-no-sort",
        widthFixed: true,
        widgets: ['zebra']
    });

    var data = {"OkPercent": 100.0, "KoPercent": 0.0};
    var dataset = [
        {
            "label" : "FAIL",
            "data" : data.KoPercent,
            "color" : "#FF6347"
        },
        {
            "label" : "PASS",
            "data" : data.OkPercent,
            "color" : "#9ACD32"
        }];
    $.plot($("#flot-requests-summary"), dataset, {
        series : {
            pie : {
                show : true,
                radius : 1,
                label : {
                    show : true,
                    radius : 3 / 4,
                    formatter : function(label, series) {
                        return '<div style="font-size:8pt;text-align:center;padding:2px;color:white;">'
                            + label
                            + '<br/>'
                            + Math.round10(series.percent, -2)
                            + '%</div>';
                    },
                    background : {
                        opacity : 0.5,
                        color : '#000'
                    }
                }
            }
        },
        legend : {
            show : true
        }
    });

    // Creates APDEX table
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [1.0, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [1.0, 500, 1500, "登录 POST /baseUserInfo/login"], "isController": false}, {"data": [1.0, 500, 1500, "A2-反向 不存在的患者 id（期望业务错误）"], "isController": false}, {"data": [1.0, 500, 1500, "A2-01 患者分页 POST /basePatientInfo/page"], "isController": false}, {"data": [1.0, 500, 1500, "A2-04 缺陷复现 患者分页带 patientName 过滤（当前实现返回参数格式错误）"], "isController": false}, {"data": [1.0, 500, 1500, "A2-反向 分页参数为空（期望参数类错误）"], "isController": false}, {"data": [1.0, 500, 1500, "A2-03 患者详情 GET /basePatientInfo/detail/42"], "isController": false}, {"data": [1.0, 500, 1500, "A2-06 预约链接 POST /basePatientInfo/getLink"], "isController": false}, {"data": [1.0, 500, 1500, "A2-02 关联患者分页 POST /basePatientInfo/queryPatientByPage"], "isController": false}]}, function(index, item){
        switch(index){
            case 0:
                item = item.toFixed(3);
                break;
            case 1:
            case 2:
                item = formatDuration(item);
                break;
        }
        return item;
    }, [[0, 0]], 3);

    // Create statistics table
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 48, 0, 0.0, 9.208333333333332, 2, 72, 5.0, 23.1, 39.94999999999992, 72.0, 0.03308042886019315, 0.03375075981610038, 0.015028604664064799], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["登录 POST /baseUserInfo/login", 6, 0, 0.0, 11.0, 4, 24, 5.0, 24.0, 24.0, 24.0, 0.004135216051254624, 0.002628931298209727, 0.0017822350429235426], "isController": false}, {"data": ["A2-反向 不存在的患者 id（期望业务错误）", 6, 0, 0.0, 5.333333333333334, 3, 7, 5.5, 7.0, 7.0, 7.0, 0.004136299335710326, 0.0014460890255706025, 0.0017651980563529422], "isController": false}, {"data": ["A2-01 患者分页 POST /basePatientInfo/page", 6, 0, 0.0, 12.0, 7, 24, 10.5, 24.0, 24.0, 24.0, 0.00413631644475329, 0.022456212781769323, 0.0019375518763020778], "isController": false}, {"data": ["A2-04 缺陷复现 患者分页带 patientName 过滤（当前实现返回参数格式错误）", 6, 0, 0.0, 3.666666666666667, 3, 5, 3.5, 5.0, 5.0, 5.0, 0.004136302187207658, 0.001353184797572818, 0.002096426596836694], "isController": false}, {"data": ["A2-反向 分页参数为空（期望参数类错误）", 6, 0, 0.0, 3.833333333333333, 2, 5, 4.0, 5.0, 5.0, 5.0, 0.004136302187207658, 0.0014460900224808025, 0.0018177109221127405], "isController": false}, {"data": ["A2-03 患者详情 GET /basePatientInfo/detail/42", 6, 0, 0.0, 6.666666666666667, 4, 11, 6.0, 11.0, 11.0, 11.0, 0.004136305038708921, 0.0014460910193923769, 0.0017490430485946904], "isController": false}, {"data": ["A2-06 预约链接 POST /basePatientInfo/getLink", 6, 0, 0.0, 13.333333333333334, 4, 53, 5.5, 53.0, 53.0, 53.0, 0.004136299335710326, 0.0014460890255706025, 0.0018904180557738604], "isController": false}, {"data": ["A2-02 关联患者分页 POST /basePatientInfo/queryPatientByPage", 6, 0, 0.0, 17.833333333333332, 5, 72, 7.0, 72.0, 72.0, 72.0, 0.004136310741723242, 0.0015376519749505022, 0.001994100328285196], "isController": false}]}, function(index, item){
        switch(index){
            // Errors pct
            case 3:
                item = item.toFixed(2) + '%';
                break;
            // Mean
            case 4:
            // Mean
            case 7:
            // Median
            case 8:
            // Percentile 1
            case 9:
            // Percentile 2
            case 10:
            // Percentile 3
            case 11:
            // Throughput
            case 12:
            // Kbytes/s
            case 13:
            // Sent Kbytes/s
                item = item.toFixed(2);
                break;
        }
        return item;
    }, [[0, 0]], 0, summaryTableHeader);

    // Create error table
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": []}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 48, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
